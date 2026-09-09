#!/usr/bin/env python3
"""Label 10-second subclips with any of several multimodal models.

One frozen protocol, several providers, so the only thing that varies between runs is
the model (or the prompt, if you deliberately change it).

  python3 label_clips_multimodel.py --model claude-opus-5   --frames 5 --prompt prompts/prompt_v2.txt
  python3 label_clips_multimodel.py --model gpt-4o          --frames 5 --prompt prompts/prompt_v1.txt
  python3 label_clips_multimodel.py --model claude-opus-5 --frames 5 --limit 20 --estimate-only

Output CSV matches the original schema plus token/cost columns, and is resumable: rerun
the same command and it picks up where it stopped.
"""
import argparse, base64, csv, json, os, random, re, subprocess, sys, threading, time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

LABELS = ["Resting","Locomotion","Feeding","Social","ObjectInteraction","OutOfFrame","Uncertain"]


def load_dotenv(path=".env"):
    """Read KEY=value lines from a .env beside the script, if present.

    Exports made in one terminal do not reach a separately spawned shell, so a
    file next to the project is the reliable way to supply credentials. Keep it
    out of version control - see .gitignore.
    """
    f = Path(path)
    if not f.exists():
        return
    for line in f.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))

SCHEMA = {
    "type": "object",
    "properties": {
        "behavior_label": {"type": "string", "enum": LABELS},
        "confidence": {"type": "number"},
        "notes": {"type": "string"},
    },
    "required": ["behavior_label", "confidence", "notes"],
    "additionalProperties": False,
}

# USD per million tokens. Anthropic list prices; OpenAI figures must be confirmed against
# their current pricing page before you quote them in a paper.
PRICING = {
    "claude-opus-5":     {"in": 5.00, "out": 25.00, "provider": "anthropic"},
    "claude-sonnet-5":   {"in": 3.00, "out": 15.00, "provider": "anthropic"},
    "claude-haiku-4-5":  {"in": 1.00, "out":  5.00, "provider": "anthropic"},
    "gpt-4o":            {"in": 2.50, "out": 10.00, "provider": "openai"},
    # gpt-5.6 pricing not verified against OpenAI's page - confirm before quoting.
    "gpt-5.6":           {"in": 1.25, "out": 10.00, "provider": "openai"},
}


def provider_for(model):
    if model in PRICING:
        return PRICING[model]["provider"]
    return "anthropic" if model.startswith("claude") else "openai"


def frame_times(n):
    if n <= 1:
        return [5]
    if n == 3:
        return [1, 5, 9]
    step = 10 / n
    return sorted({max(1, min(9, int(round(i * step)))) for i in range(n)})


def extract_frames(mp4, out_dir, times):
    out_dir.mkdir(parents=True, exist_ok=True)
    frames = []
    for t in times:
        p = out_dir / f"frame_{t:02d}.jpg"
        if not p.exists():
            subprocess.run(["ffmpeg", "-nostdin", "-y", "-ss", str(t), "-i", str(mp4),
                            "-frames:v", "1", "-q:v", "2", str(p)],
                           check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        frames.append(p)
    return frames


def split_prompt(path):
    """prompt files are 'SYSTEM:\\n...\\n\\nUSER:\\n...'"""
    txt = Path(path).read_text()
    if "USER:" in txt:
        sysp, userp = txt.split("USER:", 1)
        return sysp.replace("SYSTEM:", "").strip(), userp.strip()
    return "", txt.strip()


# Billing exhaustion arrives as HTTP 429, the same status as a rate limit, but no
# amount of backoff fixes it. Retrying it burns hours and produces nothing.
FATAL_MARKERS = ("no credits remaining", "insufficient_quota", "exceeded your current quota",
                 "billing", "payment required", "account is not active")


def is_fatal(e):
    return any(k in str(e).lower() for k in FATAL_MARKERS)


def is_transient(e):
    if is_fatal(e):
        return False
    s = str(e).lower()
    return any(k in s for k in ["429", "rate limit", "timeout", "timed out", "overloaded",
                                "503", "502", "504", "connection", "apiconnection"])


# ---------------------------------------------------------------- providers --

class AnthropicRunner:
    def __init__(self, model):
        import anthropic
        self.anthropic = anthropic
        # Identity-linked keys must name the workspace the request acts in.
        headers = {}
        ws = os.environ.get("ANTHROPIC_WORKSPACE_ID")
        if ws:
            headers["anthropic-workspace-id"] = ws
        self.client = anthropic.Anthropic(max_retries=0, timeout=120.0,
                                          default_headers=headers or None)
        self.model = model

    def label(self, system, user, frames, effort=None):
        content = [{"type": "image",
                    "source": {"type": "base64", "media_type": "image/jpeg",
                               "data": base64.standard_b64encode(p.read_bytes()).decode()}}
                   for p in frames]
        content.append({"type": "text", "text": user})
        kwargs = dict(
            model=self.model, max_tokens=1000,
            system=[{"type": "text", "text": system}],
            messages=[{"role": "user", "content": content}],
            output_config={"format": {"type": "json_schema", "schema": SCHEMA}},
        )
        if effort:
            kwargs["output_config"]["effort"] = effort
        r = self.client.messages.create(**kwargs)
        if getattr(r, "stop_reason", None) == "refusal":
            raise RuntimeError("model declined this frame set")
        text = next(b.text for b in r.content if b.type == "text")
        u = r.usage
        return text, u.input_tokens, u.output_tokens


class OpenAIRunner:
    def __init__(self, model):
        from openai import OpenAI
        self.client = OpenAI()
        self.model = model

    def label(self, system, user, frames, effort=None):
        parts = [{"type": "input_text", "text": user}]
        for p in frames:
            b64 = base64.b64encode(p.read_bytes()).decode()
            parts.append({"type": "input_image", "image_url": f"data:image/jpeg;base64,{b64}"})
        r = self.client.responses.create(
            model=self.model,
            input=[{"role": "system", "content": [{"type": "input_text", "text": system}]},
                   {"role": "user", "content": parts}],
            text={"format": {"type": "json_schema", "name": "ethogram",
                             "schema": SCHEMA, "strict": True}},
        )
        u = r.usage
        return r.output_text, u.input_tokens, u.output_tokens


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", required=True)
    ap.add_argument("--frames", type=int, default=5)
    ap.add_argument("--prompt", default="prompts/prompt_v2.txt")
    ap.add_argument("--clips", default="clips")
    ap.add_argument("--out", default=None)
    ap.add_argument("--limit", type=int, default=0, help="only the first N clips (for a pilot)")
    ap.add_argument("--effort", default=None, help="Claude only; omit to use the model default")
    ap.add_argument("--estimate-only", action="store_true")
    ap.add_argument("--workers", type=int, default=8,
                    help="parallel requests. Reasoning models take ~100s per call, "
                         "so serial execution is impractical across a grid.")
    ap.add_argument("--repeat", type=int, default=1,
                    help="run the whole set N times to measure run-to-run variance. "
                         "Claude 5 models do not accept a temperature parameter, so "
                         "repeats are the only way to quantify stochasticity.")
    args = ap.parse_args()

    load_dotenv()

    clips = sorted(Path(args.clips).glob("*.mp4"))
    if args.limit:
        clips = clips[:args.limit]
    tag = f"{args.model}_{args.frames}f_{Path(args.prompt).stem}".replace("/", "-")
    out_csv = Path(args.out or f"labels_multimodel/{tag}.csv")
    out_csv.parent.mkdir(parents=True, exist_ok=True)

    system, user = split_prompt(args.prompt)
    times = frame_times(args.frames)

    # 854x480 source -> roughly 546 image tokens each for Claude's (w*h)/750 rule
    est_in = 546 * len(times) + len(system + user) // 4
    est_out = 60
    pr = PRICING.get(args.model)
    if pr:
        est = (est_in * pr["in"] + est_out * pr["out"]) / 1e6 * len(clips)
        print(f"{args.model} | {args.frames} frames {times} | {len(clips)} clips | "
              f"~{est_in} in + {est_out} out per call | estimated ${est:.2f}")
    else:
        print(f"{args.model} | {len(clips)} clips | no pricing on file, cost unknown")
    if args.estimate_only:
        return 0

    done = set()
    if out_csv.exists():
        with out_csv.open() as f:
            done = {(r["filename"] if args.repeat == 1 else f"{r['filename']}#{r.get('run','1')}")
                    for r in csv.DictReader(f) if r.get("filename")}
        print(f"  resuming: {len(done)} already done")

    runner = (AnthropicRunner if provider_for(args.model) == "anthropic" else OpenAIRunner)(args.model)
    fields = ["filename","run","species","youtube_video_id","clip_start","clip_end","behavior_label",
              "confidence","notes","model","prompt","frames_used","tokens_in","tokens_out",
              "cost_usd","raw_json","created_at"]
    new = not out_csv.exists()
    lock = threading.Lock()
    state = {"spend": 0.0, "errors": 0, "done": 0}
    total = len(clips) * args.repeat

    def one(mp4, rep):
        if state.get("aborted"):
            return None
        key = mp4.name if args.repeat == 1 else f"{mp4.name}#{rep}"
        if key in done:
            return None
        m = re.match(r"(?P<sp>[a-z]+)_yt-?(?P<vid>.+?)_t(?P<s>\d{6})-t(?P<e>\d{6})\.mp4", mp4.name)
        frames = extract_frames(mp4, Path("tmp_frames") / mp4.stem, times)
        raw = tin = tout = None
        for attempt in range(6):
            try:
                raw, tin, tout = runner.label(system, user, frames, args.effort)
                break
            except Exception as e:
                if is_fatal(e):
                    with lock:
                        if not state.get("aborted"):
                            state["aborted"] = str(e)[:200]
                            print(f"\n  ABORTING - not retryable: {str(e)[:170]}")
                    return None
                if attempt == 5 or not is_transient(e):
                    with lock:
                        print(f"\n  FAILED {mp4.name}: {type(e).__name__}: {str(e)[:150]}")
                        state["errors"] += 1
                    return None
                time.sleep(min(60, 1.5 * 2 ** attempt) * (1 + random.random() * 0.5))
        if raw is None:
            return None
        try:
            d = json.loads(raw)
        except json.JSONDecodeError:
            d = {"behavior_label": "Uncertain", "confidence": 0.0, "notes": "unparseable"}
            with lock:
                state["errors"] += 1
        cost = ((tin * pr["in"] + tout * pr["out"]) / 1e6) if pr else 0.0
        return {
            "filename": mp4.name, "run": rep,
            "species": m.group("sp") if m else "",
            "youtube_video_id": m.group("vid") if m else "",
            "clip_start": m.group("s") if m else "", "clip_end": m.group("e") if m else "",
            "behavior_label": d.get("behavior_label", "Uncertain"),
            "confidence": d.get("confidence", 0.0), "notes": d.get("notes", ""),
            "model": args.model, "prompt": Path(args.prompt).name,
            "frames_used": ";".join(p.name for p in frames),
            "tokens_in": tin, "tokens_out": tout, "cost_usd": round(cost, 6),
            "raw_json": raw, "created_at": datetime.now(timezone.utc).isoformat(),
        }

    t0 = time.time()
    with out_csv.open("a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        if new:
            w.writeheader()
        jobs = [(c, r) for r in range(1, args.repeat + 1) for c in clips]
        with ThreadPoolExecutor(max_workers=args.workers) as ex:
            futs = {ex.submit(one, c, r): (c, r) for c, r in jobs}
            for fut in as_completed(futs):
                row = fut.result()
                with lock:
                    state["done"] += 1
                    if row:
                        w.writerow(row)
                        fh.flush()
                        state["spend"] += row["cost_usd"]
                    el = time.time() - t0
                    rate = state["done"] / max(el, 1)
                    eta = (total - state["done"]) / max(rate, 1e-9)
                    print(f"\r  {state['done']}/{total}  ${state['spend']:.3f}  "
                          f"err={state['errors']}  {rate*60:.0f}/min  eta {eta/60:.0f}m    ",
                          end="", flush=True)
    print(f"\nwrote {out_csv}  spend ${state['spend']:.4f}  errors {state['errors']}")
    if state.get("aborted"):
        print(f"  ABORTED: {state['aborted']}")
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
