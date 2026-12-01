#!/usr/bin/env python3
"""Preliminary numbers behind analysis/ANALYSIS_OUTLINE.md.

Point estimates only, no intervals. Reads the released CSVs; no API calls, no video.
Run from anywhere:  python3 analysis/explore_reframing.py
"""
import glob, os, re, sys, warnings
import numpy as np, pandas as pd
from sklearn.metrics import accuracy_score, f1_score, cohen_kappa_score, roc_auc_score

warnings.filterwarnings('ignore')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
from analyze_benchmark import load, gold_set, LAB, EX, dpath

pd.set_option('display.width', 250)
gold, H = gold_set()
H['video'] = H.filename.str.extract(r'_yt-?(.+?)_t\d{6}-')[0]
H['sp'] = H.filename.str.split('_').str[0]
Hs = H.set_index('filename')
G = gold.set_index('filename'); G['sp'] = G.index.str.split('_').str[0]

conds = {os.path.basename(f)[:-4]: load(f) for f in sorted(glob.glob(dpath('labels_multimodel', '*.csv')))}
def vote(d):
    piv = d.pivot_table(index='filename', columns='run', values='behavior_label', aggfunc='first')
    return piv.mode(axis=1)[0]
V = {n: vote(d) for n, d in conds.items()}
allruns = pd.concat([d[['filename', 'run', 'behavior_label']].assign(c=n) for n, d in conds.items()])
REF = 'gpt-5.6_5f_prompt_v2'
short = lambda n: n.replace('_prompt', '').replace('claude-', '')

def score(pred, name):
    j = G.join(pred.rename('m')).dropna()
    print(f"  {name:<40} acc={accuracy_score(j.gold, j.m):.3f} "
          f"mF1={f1_score(j.gold, j.m, labels=LAB, average='macro', zero_division=0):.3f} "
          f"k={cohen_kappa_score(j.gold, j.m):.3f}")

def sec(t): print("\n" + "=" * 90 + f"\n{t}\n" + "=" * 90)

# ------------------------------------------------------------------ 2.1
sec("2.1  Human disagreement as a difficulty probe; transitions per video")
ar = allruns.merge(H[['filename', 'h1', 'h2']], on='filename')
ar['hdis'] = ar.h1 != ar.h2; ar['err1'] = ar.behavior_label != ar.h1
print("  pooled model error rate vs annotator 1, by human disagreement:", ar.groupby('hdis').err1.mean().round(3).to_dict())
def transitions(s): return sum(a != b for a, b in zip(s, s[1:]))
tr = {'human1': Hs.sort_index().groupby('video').h1.apply(lambda s: transitions(s.tolist())).sum(),
      'human2': Hs.sort_index().groupby('video').h2.apply(lambda s: transitions(s.tolist())).sum()}
for n, d in conds.items():
    r = d[d.run == 1].sort_values('filename'); r['video'] = r.filename.str.extract(r'_yt-?(.+?)_t\d{6}-')[0]
    tr[short(n)] = r.groupby('video').behavior_label.apply(lambda s: transitions(s.tolist())).sum()
print("  label transitions summed over videos (run 1):", {k: int(v) for k, v in tr.items()})

# ------------------------------------------------------------------ 2.2
sec("2.2  Benchmark on Gold-319, and abstention on the 14 consensus OutOfFrame/Uncertain windows")
for n in V: score(V[n], short(n))
exw = H[(H.h1 == H.h2) & H.h1.isin(EX)].set_index('filename')
for n in V:
    j = exw.join(V[n].rename('m'))
    print(f"  {short(n):<40} matches human OoF/Unc label on {(j.m == j.h1).mean():.2f} of {len(j)}")

# ------------------------------------------------------------------ 2.3
sec("2.3  Rater agreement: 2 humans + 8 conditions, all 348 windows")
R = {'human1': Hs.h1, 'human2': Hs.h2, **{short(n): V[n].reindex(Hs.index) for n in V}}
names = list(R)
M = pd.DataFrame([[cohen_kappa_score(R[a], R[b]) for b in names] for a in names], index=names, columns=names)
print(M.round(2).to_string())
mods = [n for n in names if not n.startswith('human')]
mm = M.loc[mods, mods].where(~np.eye(len(mods), dtype=bool)).stack()
mh = M.loc[mods, ['human1', 'human2']].stack()
print(f"\n  mean model-model kappa {mm.mean():.3f}   mean model-human kappa {mh.mean():.3f}   human-human {M.loc['human1','human2']:.3f}")

# ------------------------------------------------------------------ 2.4
sec("2.4  Shared error: unanimity across runs, per-video difficulty, ensembles")
top = allruns.groupby('filename').behavior_label.agg(lambda s: (s.value_counts().index[0], s.value_counts().iloc[0] / len(s)))
j = G.join(pd.DataFrame(top.tolist(), index=top.index, columns=['plur', 'share']))
for thr in [1.0, 0.9, 0.75]:
    k = j[j.share >= thr]; w = k[k.plur != k.gold]
    print(f"  >= {thr:.0%} of 24 runs agree: n={len(k)}, plurality correct {(k.plur == k.gold).mean():.3f}; "
          f"wrong by class {w.gold.value_counts().to_dict()}; wrong by video {w.video.value_counts().head(3).to_dict()}")
good = allruns[~allruns.c.str.contains('haiku|1f')]
top2 = good.groupby('filename').behavior_label.agg(lambda s: (s.value_counts().index[0], s.value_counts().iloc[0] / len(s)))
j2 = G.join(pd.DataFrame(top2.tolist(), index=top2.index, columns=['plur', 'share']))
k = j2[j2.share >= 1.0]
print(f"  18 runs of the five functioning 3f/5f conditions, unanimous: n={len(k)} ({len(k)/len(j2):.0%}), "
      f"correct {(k.plur == k.gold).mean():.3f}, wrong {int((k.plur != k.gold).sum())}, "
      f"of which gold Feeding called ObjectInteraction {int(((k.plur == 'ObjectInteraction') & (k.gold == 'Feeding')).sum())}")
pv = pd.DataFrame({short(n): G.join(V[n].rename('m')).groupby('video').apply(lambda g: (g.m == g.gold).mean()) for n in V})
print(f"\n  per-video accuracy, mean Spearman correlation across conditions: "
      f"{pv.corr('spearman').where(~np.eye(8, dtype=bool)).stack().mean():.3f}")
print(pv.round(2).assign(sp=G.groupby('video').sp.first(), n=G.groupby('video').size()).sort_values(short(REF)).to_string())
print("\n  ensembles (majority over condition majority-votes):")
def ens(ns): return pd.concat([V[n] for n in ns], axis=1).mode(axis=1)[0]
score(V[REF], 'best single (gpt-5.6 5f v2)')
score(ens(['gpt-5.6_5f_prompt_v2', 'claude-opus-5_5f_prompt_v2', 'claude-sonnet-5_5f_prompt_v2']), 'gpt + opus + sonnet (5f v2)')
score(ens([n for n in V if not re.search('haiku|1f', n)]), 'six functioning 3f/5f conditions')
score(ens(list(V)), 'all 8 conditions')
score(allruns.groupby('filename').behavior_label.agg(lambda s: s.mode()[0]), 'all 24 runs')

# ------------------------------------------------------------------ 2.5
sec("2.5  Notes: does the stated substrate track the label?  Giraffe Uncertain-on-Feeding")
food = re.compile(r'\b(?:hay|food|feed|feeder|eat|eating|browse|leaves|leaf|bamboo|grass|forage|foraging|chew|mouth|vegetation|branch|fruit|vegetable|carrot|straw|graze|grazing)\b', re.I)
obj = re.compile(r'\b(?:ball|toy|barrier|railing|fence|fixture|object|box|enrichment|tire|log|pole|structure|bar|wall|gate|barrel)\b', re.I)
stand = re.compile(r'\b(?:standing|stationary|stands|no defined|does not match|no clearly)\b', re.I)
for n, d in conds.items():
    x = G.join(d.set_index('filename')[['behavior_label', 'notes']], how='inner')
    f = x[x.gold == 'Feeding'].assign(food=lambda t: t.notes.fillna('').str.contains(food),
                                      obj=lambda t: t.notes.fillna('').str.contains(obj))
    fo, ff = f[f.behavior_label == 'ObjectInteraction'], f[f.behavior_label == 'Feeding']
    print(f"  {short(n):<22} gold Feeding -> OI: food-word {fo.food.mean():.2f} obj-word {fo.obj.mean():.2f} (n={len(fo)}) | "
          f"-> Feeding: food-word {ff.food.mean():.2f} obj-word {ff.obj.mean():.2f} (n={len(ff)})")
print("\n  Uncertain rate on gold-Feeding rows, by species (per-run rows):")
for n, d in conds.items():
    x = G.join(d.set_index('filename')[['behavior_label', 'notes']], how='inner')
    f = x[x.gold == 'Feeding']
    u = f.groupby('sp').behavior_label.apply(lambda s: (s == 'Uncertain').mean()).round(2).to_dict()
    gu = f[(f.sp == 'giraffes') & (f.behavior_label == 'Uncertain')]
    st = gu.notes.fillna('').str.contains(stand).mean() if len(gu) else float('nan')
    print(f"  {short(n):<22} {u}   giraffe Uncertain notes with standing/undefined phrase: {st:.2f} (n={len(gu)})")

# ------------------------------------------------------------------ 2.6
sec("2.6  Levers: temporal smoothing and taxonomy merge")
def smooth(pred, k):
    s = pred.sort_index(); vid = s.index.str.extract(r'_yt-?(.+?)_t\d{6}-')[0].values
    idx, vals, out = s.index.tolist(), s.values, {}
    for i in range(len(idx)):
        win = [vals[j] for j in range(max(0, i - k), min(len(idx), i + k + 1)) if vid[j] == vid[i]]
        m = pd.Series(win).mode(); out[idx[i]] = vals[i] if len(m) > 1 else m[0]
    return pd.Series(out)
for n in ['gpt-5.6_5f_prompt_v2', 'claude-opus-5_5f_prompt_v2', 'claude-sonnet-5_5f_prompt_v2', 'gpt-5.6_1f_prompt_v2', 'claude-haiku-4-5_5f_prompt_v2']:
    score(V[n], short(n)); score(smooth(V[n], 1), '   smoothed +/-1'); score(smooth(V[n], 2), '   smoothed +/-2')
print("\n  merge Feeding + ObjectInteraction (species prior refit leave-one-video-out):")
mp = {'ObjectInteraction': 'Feeding'}; LAB2 = ['Feeding', 'Locomotion', 'Resting', 'Social']
gc = G.assign(g2=G.gold.replace(mp)); lo = {}
for v in gc.video.unique():
    m = gc[gc.video != v].groupby('sp').g2.agg(lambda s: s.mode()[0]).to_dict()
    for fn, r in gc[gc.video == v].iterrows(): lo[fn] = m[r.sp]
gc['spb'] = pd.Series(lo)
print(f"  {'species prior':<40} acc={accuracy_score(gc.g2, gc.spb):.3f} mF1={f1_score(gc.g2, gc.spb, labels=LAB2, average='macro', zero_division=0):.3f}")
for n in V:
    p = V[n].reindex(gc.index).replace(mp)
    print(f"  {short(n):<40} acc={accuracy_score(gc.g2, p):.3f} mF1={f1_score(gc.g2, p, labels=LAB2, average='macro', zero_division=0):.3f}   (unmerged acc {accuracy_score(G.gold, V[n].reindex(G.index)):.3f})")

# ------------------------------------------------------------------ 2.7
sec("2.7  Activity budgets: total variation distance per video vs annotator 1")
def budget(lbl, vid): return pd.crosstab(vid, lbl, normalize='index')
def tvd(a, b):
    a, b = a.align(b, fill_value=0); return 0.5 * (a - b).abs().sum(axis=1)
hb, hb2 = budget(Hs.h1, Hs.video), budget(Hs.h2, Hs.video)
print(f"  {'annotator 2':<40} mean TVD={tvd(hb, hb2).mean():.3f}")
for n in V:
    t = tvd(hb, budget(V[n].reindex(Hs.index), Hs.video))
    print(f"  {short(n):<40} mean TVD={t.mean():.3f} median={t.median():.3f} max={t.max():.3f}")
hs = pd.crosstab(Hs.sp, Hs.h1, normalize='index')
print("\n  species-pooled budget TVD vs annotator 1:")
print(f"  {'annotator 2':<40}", tvd(hs, pd.crosstab(Hs.sp, Hs.h2, normalize='index')).round(3).to_dict())
for n in V:
    print(f"  {short(n):<40}", tvd(hs, pd.crosstab(Hs.sp, V[n].reindex(Hs.index), normalize='index')).round(3).to_dict())

# ------------------------------------------------------------------ 2.8 / 2.9
sec("2.8  Run reliability and confidence calibration;  2.9 cost per 1,000 windows")
for n, d in conds.items():
    piv = d.pivot_table(index='filename', columns='run', values='behavior_label', aggfunc='first')
    ks = np.mean([cohen_kappa_score(piv[a], piv[b]) for a, b in [(1, 2), (1, 3), (2, 3)]])
    x = G.join(d.set_index('filename')[['behavior_label', 'confidence']], how='inner')
    x['ok'] = (x.behavior_label == x.gold).astype(float)
    x['b'] = pd.cut(x.confidence, np.linspace(0, 1, 11), include_lowest=True)
    g = x.groupby('b', observed=True).agg(acc=('ok', 'mean'), conf=('confidence', 'mean'), n=('ok', 'size'))
    ece = (g.n / len(x) * (g.acc - g.conf).abs()).sum()
    auc = roc_auc_score(x.ok, x.confidence)
    print(f"  {short(n):<22} unanimous {(piv.nunique(axis=1) == 1).mean():.3f} run-kappa {ks:.3f} | "
          f"mean conf {x.confidence.mean():.3f} acc {x.ok.mean():.3f} ECE {ece:.3f} AUROC {auc:.3f} | "
          f"USD/1000 windows {d.cost_usd.mean() * 1000:.2f}")
