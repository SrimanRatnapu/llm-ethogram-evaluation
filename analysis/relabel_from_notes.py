#!/usr/bin/env python3
"""Text-only relabelling from the models' own notes.  No video, no frames.

Every model annotation in data/labels_multimodel/ carries a <=15-word free-text note
("Elephant repeatedly manipulates the large ball with its trunk").  This script sends
ONLY that note (plus the taxonomy, and optionally species and a husbandry hint) to a
reader model and asks for a label.  Three arms:

  blind      taxonomy + note
  species    taxonomy + note + species
  husbandry  taxonomy + note + species + a short zoo-husbandry knowledge paragraph
  husbandry_feeder / husbandry_posture   the two halves of that paragraph separately

Questions it answers (see analysis/TIERED_ANALYSIS_PLAN.md, section 4):
  1. Is the note a sufficient rationale?  agreement(note-only label, original label)
  2. Does injecting domain knowledge as TEXT move the Feeding/ObjectInteraction boundary,
     and at what cost to true ObjectInteraction windows?
  3. Does any arm improve accuracy against the human gold standard?

Usage
  python3 analysis/relabel_from_notes.py --estimate-only
  python3 analysis/relabel_from_notes.py --arm blind --limit 50          # smoke test
  python3 analysis/relabel_from_notes.py --arm husbandry --workers 8     # full run, resumable
  python3 analysis/relabel_from_notes.py --eval                          # score whatever is done

Needs ANTHROPIC_API_KEY (put it in .env at the repo root; .env is gitignored).
Requests are deduplicated on (species, note): 8,352 rows collapse to ~6,540 unique items.
"""
import argparse, csv, hashlib, json, os, sys, threading, time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from analyze_benchmark import load, gold_set, cluster_boot, LAB, EX, dpath   # noqa: E402
from label_clips_multimodel import load_dotenv                                # noqa: E402

LABELS = ["Resting", "Locomotion", "Feeding", "Social", "ObjectInteraction", "OutOfFrame", "Uncertain"]
OUT_DIR = ROOT / "data" / "relabel_from_notes"

TAXONOMY = """BEHAVIOR LABELS (choose exactly one):
- Resting: Lying or sitting with no locomotion.
- Locomotion: Walking, climbing, or swimming.
- Feeding: Eating or manipulating food.
- Social: Direct interaction with another animal (physical contact, grooming, directed gestures).
- ObjectInteraction: Manipulating toys or enclosure objects that are not food.
- OutOfFrame: The focal animal is not visible for most of the subclip.
- Uncertain: No single behavior occupies more than half of the subclip."""

FEEDER_CLAUSE = """- In zoo enclosures, large balls, barrels, hanging or wall-mounted fixtures, boxes with holes,
  hay nets and browse racks are usually food-delivery ("enrichment feeder") devices. An animal
  repeatedly working such a device with its trunk or mouth is most often extracting food.
- Logs, rocks, and plain barriers are usually not feeders; manipulating them is ObjectInteraction."""
POSTURE_CLAUSE = """- Elephants and giraffes feed standing. A trunk lowered to the ground or into vegetation, or
  a giraffe with its head in foliage or at a feeder, is Feeding.
- A giraffe or elephant standing still is NOT Resting under this taxonomy (Resting requires
  lying or sitting); if the note gives no other behavior, prefer Uncertain over Resting."""
# Keep this literal byte-identical to the text used for the 2026-09-10 run (bullet order matters for resumability).
HUSBANDRY = """ZOO HUSBANDRY CONTEXT (use it when the note is compatible with it):
- In zoo enclosures, large balls, barrels, hanging or wall-mounted fixtures, boxes with holes,
  hay nets and browse racks are usually food-delivery ("enrichment feeder") devices. An animal
  repeatedly working such a device with its trunk or mouth is most often extracting food.
- Elephants and giraffes feed standing. A trunk lowered to the ground or into vegetation, or
  a giraffe with its head in foliage or at a feeder, is Feeding.
- A giraffe or elephant standing still is NOT Resting under this taxonomy (Resting requires
  lying or sitting); if the note gives no other behavior, prefer Uncertain over Resting.
- Logs, rocks, and plain barriers are usually not feeders; manipulating them is ObjectInteraction."""
HUSBANDRY_FEEDER = "ZOO HUSBANDRY CONTEXT (use it when the note is compatible with it):\n" + FEEDER_CLAUSE
HUSBANDRY_POSTURE = "ZOO HUSBANDRY CONTEXT (use it when the note is compatible with it):\n" + POSTURE_CLAUSE

SYSTEM = ("You are an expert animal behavior annotator. You will be shown a short note written by "
          "another annotator who watched a 10-second clip of a captive animal. You did NOT see the "
          "clip. Assign the single behavior label the note best supports, using only the note and the "
          "context provided. Return JSON only.")

SCHEMA = {
    "type": "object",
    "properties": {
        "behavior_label": {"type": "string", "enum": LABELS},
        "confidence": {"type": "number"},
        "reason": {"type": "string"},
    },
    "required": ["behavior_label", "confidence", "reason"],
    "additionalProperties": False,
}


def user_prompt(arm, species, note):
    parts = [TAXONOMY]
    if arm != "blind":
        parts.append(f"SPECIES: {species}")
    if arm == "husbandry":
        parts.append(HUSBANDRY)
    elif arm == "husbandry_feeder":
        parts.append(HUSBANDRY_FEEDER)
    elif arm == "husbandry_posture":
        parts.append(HUSBANDRY_POSTURE)
    parts.append(f'NOTE FROM THE ORIGINAL ANNOTATOR:\n"{note}"')
    parts.append('Return STRICT JSON: {"behavior_label": <label>, "confidence": <0-1>, "reason": "<= 12 words"}')
    return "\n\n".join(parts)


def item_key(arm, species, note):
    return hashlib.sha1(f"{arm}|{species}|{note}".encode()).hexdigest()[:16]


def unique_items(conditions):
    frames = []
    for f in sorted((ROOT / "data" / "labels_multimodel").glob("*.csv")):
        name = f.stem
        if conditions and name not in conditions:
            continue
        d = load(str(f))
        frames.append(d[["species", "notes"]].assign(condition=name))
    allr = pd.concat(frames)
    allr["notes"] = allr.notes.fillna("").astype(str).str.strip()
    allr = allr[allr.notes != ""]
    return allr.drop_duplicates(["species", "notes"]).reset_index(drop=True)


# ------------------------------------------------------------------ inference
def run(args):
    import anthropic
    client = anthropic.Anthropic()
    items = unique_items(args.conditions)
    if args.limit:
        items = items.head(args.limit)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUT_DIR / f"{args.arm}_{args.model}.csv"
    done = set()
    if out.exists():
        done = set(pd.read_csv(out).key)
    todo = [(item_key(args.arm, r.species, r.notes), r.species, r.notes) for r in items.itertuples()]
    todo = [t for t in todo if t[0] not in done]
    print(f"arm={args.arm} model={args.model} unique items={len(items)} done={len(done)} todo={len(todo)}")
    if not todo:
        return
    lock = threading.Lock()
    write_header = not out.exists()
    fh = open(out, "a", newline="")
    w = csv.DictWriter(fh, fieldnames=["key", "arm", "model", "species", "note", "behavior_label",
                                       "confidence", "reason", "tokens_in", "tokens_out", "stop_reason", "created_at"])
    if write_header:
        w.writeheader()

    def one(key, species, note):
        for attempt in range(8):
            try:
                r = client.messages.create(
                    model=args.model, max_tokens=256,
                    system=SYSTEM,
                    messages=[{"role": "user", "content": user_prompt(args.arm, species, note)}],
                    output_config={"format": {"type": "json_schema", "schema": SCHEMA},
                                   "effort": args.effort},
                )
                if r.stop_reason == "refusal":
                    data = {"behavior_label": "", "confidence": None, "reason": "refusal"}
                else:
                    text = next(b.text for b in r.content if b.type == "text")
                    data = json.loads(text)
                return {"key": key, "arm": args.arm, "model": args.model, "species": species, "note": note,
                        **data, "tokens_in": r.usage.input_tokens, "tokens_out": r.usage.output_tokens,
                        "stop_reason": r.stop_reason, "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
            except anthropic.RateLimitError:
                time.sleep(min(90, 2 ** attempt * 3))
            except anthropic.APIConnectionError:
                time.sleep(min(90, 2 ** attempt * 3))
            except anthropic.APIStatusError as e:
                if e.status_code >= 500 or e.status_code == 529:
                    time.sleep(min(90, 2 ** attempt * 3))
                else:
                    raise
        print(f"  gave up on {key} after 8 attempts; rerun to resume", file=sys.stderr)
        return None

    n_ok = 0
    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = {ex.submit(one, *t): t for t in todo}
        for fut in as_completed(futs):
            row = fut.result()
            if row is None:
                continue
            with lock:
                w.writerow(row); fh.flush(); n_ok += 1
                if n_ok % 100 == 0:
                    print(f"  {n_ok}/{len(todo)}")
    fh.close()
    print(f"wrote {out}")


def estimate(args):
    items = unique_items(args.conditions)
    n = len(items) if not args.limit else min(args.limit, len(items))
    # rough: ~450 input tokens (blind) to ~650 (husbandry); ~60 output tokens
    tin = {"blind": 700, "species": 720, "husbandry": 900, "husbandry_feeder": 800, "husbandry_posture": 800}[args.arm]
    price = {"claude-opus-5": (5, 25), "claude-sonnet-5": (2, 10), "claude-haiku-4-5": (1, 5)}.get(args.model, (5, 25))
    usd = n * (tin * price[0] + 60 * price[1]) / 1e6
    print(f"arm={args.arm} model={args.model}: {n} unique (species, note) items, ~${usd:.2f} at list price "
          f"(halve it with the Batches API). All three arms on Opus 5: ~${3*usd:.0f}.")


# ------------------------------------------------------------------ evaluation
def evaluate(args):
    from sklearn.metrics import accuracy_score, f1_score, cohen_kappa_score
    gold, H = gold_set()
    G = gold.set_index("filename")
    files = sorted(OUT_DIR.glob("*.csv"))
    if not files:
        print("nothing in", OUT_DIR); return
    rel = pd.concat([pd.read_csv(f) for f in files])
    rel = rel[rel.behavior_label.isin(LABELS)]
    print(f"relabels loaded: {len(rel)} rows, arms={sorted(rel.arm.unique())}, readers={sorted(rel.model.unique())}\n")
    for f in sorted((ROOT / "data" / "labels_multimodel").glob("*.csv")):
        cond = f.stem
        d = load(str(f)); d["notes"] = d.notes.fillna("").astype(str).str.strip()
        for (arm, reader), r in rel.groupby(["arm", "model"]):
            m = d.merge(r[["species", "note", "behavior_label"]].rename(columns={"note": "notes", "behavior_label": "relab"}),
                        on=["species", "notes"], how="inner")
            if len(m) < 0.9 * len(d):
                print(f"  {cond} {arm}/{reader}: only {len(m)}/{len(d)} rows relabelled, skipping"); continue
            # 1. rationale sufficiency: note-only label == original label
            suff = (m.relab == m.behavior_label).mean()
            # 2/3. replace labels, majority vote, score vs gold
            def vote(col):
                piv = m.pivot_table(index="filename", columns="run", values=col, aggfunc="first")
                return piv.mode(axis=1)[0]
            v0, v1 = vote("behavior_label"), vote("relab")
            j = G.join(v0.rename("orig")).join(v1.rename("new")).dropna()
            acc0, acc1 = accuracy_score(j.gold, j.orig), accuracy_score(j.gold, j.new)
            f0 = f1_score(j.gold, j.orig, labels=LAB, average="macro", zero_division=0)
            f1 = f1_score(j.gold, j.new, labels=LAB, average="macro", zero_division=0)
            foi0 = int(((j.gold == "Feeding") & (j.orig == "ObjectInteraction")).sum())
            foi1 = int(((j.gold == "Feeding") & (j.new == "ObjectInteraction")).sum())
            oi0 = (j[j.gold == "ObjectInteraction"].orig == "ObjectInteraction").mean()
            oi1 = (j[j.gold == "ObjectInteraction"].new == "ObjectInteraction").mean()
            b = cluster_boot(j, lambda s: accuracy_score(s.gold, s.new) - accuracy_score(s.gold, s.orig), B=2000)
            lo, hi = b.min() if len(b) == 0 else pd.Series(b).quantile(0.025), pd.Series(b).quantile(0.975)
            print(f"  {cond:<32} {arm:<9} reader={reader:<16} sufficiency={suff:.3f} | acc {acc0:.3f}->{acc1:.3f} "
                  f"[paired delta CI {lo:+.3f},{hi:+.3f}] mF1 {f0:.3f}->{f1:.3f} | F->OI {foi0}->{foi1} | OI recall {oi0:.2f}->{oi1:.2f}")


def main():
    load_dotenv(str(ROOT / ".env"))
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", choices=["blind", "species", "husbandry", "husbandry_feeder", "husbandry_posture"], default="blind")
    ap.add_argument("--model", default="claude-opus-5", help="reader model (Anthropic)")
    ap.add_argument("--effort", default="low", choices=["low", "medium", "high"])
    ap.add_argument("--conditions", nargs="*", default=None, help="restrict to these condition names")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--estimate-only", action="store_true")
    ap.add_argument("--eval", action="store_true")
    args = ap.parse_args()
    if args.eval:
        return evaluate(args)
    if args.estimate_only:
        return estimate(args)
    if not os.environ.get("ANTHROPIC_API_KEY"):
        sys.exit("ANTHROPIC_API_KEY not set (add it to .env at the repo root).")
    run(args)


if __name__ == "__main__":
    main()
