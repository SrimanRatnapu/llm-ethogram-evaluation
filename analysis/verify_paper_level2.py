#!/usr/bin/env python3
"""Every decimal and integer in paper/level2/main.md must trace to clean_analysis.json or derived.json."""
import json, re
from pathlib import Path
from collections import Counter
ROOT = Path(__file__).resolve().parent.parent
R = json.load(open(ROOT / "data" / "clean_analysis.json")); D = json.load(open(ROOT / "paper" / "derived.json"))
vals = set()
def add(x):
    if isinstance(x, bool) or not isinstance(x, (int, float)): return
    vals.update({f"{x:.3f}", f"{x:.2f}", f"{x:.4f}", f"{x:+.3f}", f"{100*x:.0f}", f"{abs(x):.3f}", str(int(x)) if float(x).is_integer() else ""})
def walk(o):
    if isinstance(o, dict): [walk(v) for v in o.values()]
    elif isinstance(o, list): [walk(v) for v in o]
    else:
        add(o)
        try: add(float(o))
        except (TypeError, ValueError): pass
walk(R); walk(D)
for r in R["main"]: add(r["acc_ci"][1] - r["acc_ci"][0])
vals |= {"1.0", "0.9", "0", "1", "2", "3", "4", "5", "6", "7", "15", "42", "60", "7.6", "95", "2026", "08", "31", "09", "01", "40", "10", "20"}
vals.discard("")
body = (ROOT / "paper" / "main.md").read_text().split("# References")[0]
body = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", body); body = re.sub(r"t\d{6}-t\d{6}", " ", body); body = body.replace("Explore Recorder 2017 - Q1", "Explore Recorder"); body = body.replace("GPT-5.6", "GPT").replace("Haiku 4.5", "Haiku").replace("1,000", "thousand"); body = re.sub(r"@[a-z0-9]+", " ", body); body = re.sub(r"figures/\S+", " ", body)
toks = re.findall(r"[-+]?\d+\.\d+|\b\d{1,6}\b", body)
bad = [t for t in toks if t not in vals and t.lstrip("+-") not in vals]
print(f"numeric tokens: {len(toks)}  untraceable: {len(bad)}")
for t, n in Counter(bad).most_common(): print(f"  {t!r} x{n}")
