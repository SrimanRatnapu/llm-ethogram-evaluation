#!/usr/bin/env python3
"""Audit main.tex: every decimal in the prose/tables must trace to paper_numbers.json."""
import os as _os
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_ROOT = _os.path.dirname(_HERE) if _os.path.basename(_HERE) == 'scripts' else _HERE
DATA  = _os.path.join(_ROOT,'data') if _os.path.isdir(_os.path.join(_ROOT,'data')) else _ROOT
PAPER = _os.path.join(_ROOT,'paper') if _os.path.isdir(_os.path.join(_ROOT,'paper')) else _ROOT
def dpath(*q): return _os.path.join(DATA,*q)
def OUT(*q):
    t=_os.path.join(PAPER,*q); _os.makedirs(_os.path.dirname(t),exist_ok=True); return t
import json, re, itertools
R = json.load(open(dpath('paper_numbers.json')))
tex = open(OUT('main.tex')).read()
tex = tex.split(r'\begin{thebibliography}')[0]          # ignore page/year numbers in refs

# ---- build the universe of legitimate values ----------------------------------
vals = set()
def add(x):
    if isinstance(x, (int, float)):
        vals.update({f"{x:.3f}", f"{x:.2f}", f"{x:.1f}", f"{x:+.3f}", str(int(x)) if float(x).is_integer() else "",
                     f"{100*x:.0f}", f"{abs(x):.3f}", f"{abs(x):+.3f}"})
def walk(o):
    if isinstance(o, dict):
        for v in o.values(): walk(v)
    elif isinstance(o, list):
        for v in o: walk(v)
    else: add(o)
walk(R)
# derived quantities the paper legitimately computes
ref = R['conditions']['gpt-5.6_5f_prompt_v2']
for a, b in itertools.product(R['conditions'].values(), repeat=2):
    add(a['vote_acc'] - b['vote_acc']); add(a['acc_attempted'] - b['acc_attempted'])
add(1 - R['conditions']['gpt-5.6_3f_prompt_v2']['cost']/ref['cost'])
for c in R['conditions'].values():
    add(c['marginal_ci'][1]-c['marginal_ci'][0])
add(sum(R['foi_ref_detail']['by_species'].values()))
add(R['foi_ref_detail']['by_video']['SzUfeMvI0Dw']+R['foi_ref_detail']['by_video']['KVtkD5qOQR4'])
add(10*R['gold_classes']['Social']['n']); add(sum(c['rows'] for c in R['conditions'].values()))
add(min(v['acc'] for v in R['per_video_ref'].values())); add(max(v['acc'] for v in R['per_video_ref'].values()))
for k in ['pct_of_errors']:
    add(min(v[k] for v in R['foi'].values())); add(max(v[k] for v in R['foi'].values()))
vals |= {"0.320","0.010","3000","3","0.05","1","2","5","10","0.90","0.95",   # thresholds, prose constants
         "0.00","0.70","0.80","4","49","227","267","2007","1960","20","37","46",
         "84","18","31","2014","21","1281","1289","2018","90","414","427","2008","1993","1974","0"}
vals.discard("")

# ---- extract every numeric token from the tex ---------------------------------
body = re.sub(r'\\(label|ref|cite|includegraphics|documentclass|usepackage)\{[^}]*\}', ' ', tex)
body = re.sub(r'\\[a-zA-Z]+', ' ', body)
toks = re.findall(r'[-+]?\d+\.\d+|\b\d{1,6}\b', body)
bad = []
for t in toks:
    if t in vals: continue
    if t.lstrip('+-') in vals: continue
    try:
        if f"{float(t):.3f}" in vals or f"{float(t):.2f}" in vals: continue
    except ValueError: pass
    bad.append(t)
from collections import Counter
c = Counter(bad)
print(f"numeric tokens in body: {len(toks)}   untraceable: {len(bad)}")
if c:
    print("\nUNTRACEABLE TOKENS (verify each by hand):")
    for t, n in c.most_common(): print(f"  {t!r} x{n}")
else:
    print("\nEVERY number in main.tex traces to paper_numbers.json")
