#!/usr/bin/env python3
"""Benchmark analysis: paired model comparison with video-clustered bootstrap.

Marginal accuracies on 14 source videos carry +/-0.15 confidence intervals and cannot
separate models. Paired differences on identical windows can. Every interval here
resamples whole videos, because 348 windows drawn in runs of ~12 consecutive 10s clips
are nowhere near independent.
"""
import glob, os, re

# --- layout-agnostic paths -------------------------------------------------
# Works both from a flat working directory (data beside the scripts) and from
# the published repo layout (scripts/ + data/).
_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_HERE) if os.path.basename(_HERE) == 'scripts' else _HERE
DATA  = os.path.join(_ROOT, 'data') if os.path.isdir(os.path.join(_ROOT, 'data')) else _ROOT
def dpath(*parts): return os.path.join(DATA, *parts)
import numpy as np, pandas as pd
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, cohen_kappa_score

LAB = ['Feeding','Locomotion','ObjectInteraction','Resting','Social']
EX = {'OutOfFrame','Uncertain'}

def norm(x):
    k = re.sub(r'[^a-zA-Z]','',str(x).strip()).lower()
    return {'resting':'Resting','locomotion':'Locomotion','feeding':'Feeding','social':'Social',
            'objectinteraction':'ObjectInteraction','outofframe':'OutOfFrame',
            'uncertain':'Uncertain','playing':'ObjectInteraction'}.get(k,str(x).strip())

def load(p):
    d = pd.read_csv(p)
    c = 'filename' if 'filename' in d.columns else 'filename/clip_id'
    d = d.rename(columns={c:'filename'})
    d['filename'] = d['filename'].astype(str).str.strip()
    d['behavior_label'] = d['behavior_label'].apply(norm)
    return d

def gold_set():
    h1, h2 = load(dpath('HumanAnnotator1.csv')), load(dpath('HumanAnnotator2.csv'))
    H = (h1[['filename','behavior_label']].rename(columns={'behavior_label':'h1'})
         .merge(h2[['filename','behavior_label']].rename(columns={'behavior_label':'h2'}), on='filename'))
    g = H[(H.h1==H.h2) & ~H.h1.isin(EX)][['filename','h1']].rename(columns={'h1':'gold'}).copy()
    g['video'] = g.filename.str.extract(r'_yt-?(.+?)_t\d{6}-')[0]
    return g, H

def conditions():
    out = {}
    for f in sorted(glob.glob(dpath('labels_multimodel','*.csv'))):
        if os.path.getsize(f) == 0: continue
        d = load(f)
        if 'run' not in d.columns: d['run'] = 1
        out[os.path.basename(f)[:-4]] = d
    return out

def cluster_boot(gold, per_video_stat, B=3000, seed=0):
    rng = np.random.default_rng(seed)
    vids = gold.video.unique()
    groups = {v: gold[gold.video==v] for v in vids}
    out = []
    for _ in range(B):
        pick = rng.integers(0, len(vids), len(vids))
        s = pd.concat([groups[vids[i]] for i in pick])
        try: out.append(per_video_stat(s))
        except Exception: pass
    return np.array(out)

def main():
    gold, H = gold_set()
    conds = conditions()
    print(f"gold standard: {len(gold)} windows, {gold.video.nunique()} videos, "
          f"human kappa {cohen_kappa_score(H.h1,H.h2):.4f}\n")

    # ---- per-condition summary, averaged over runs -------------------------
    print("="*94)
    print("MAIN BENCHMARK  (accuracy and macro-F1 are means over 3 runs; +/- is sd across runs)")
    print("="*94)
    print(f"  {'condition':<34}{'N':>5}{'acc':>8}{'sd':>7}{'macroF1':>9}{'Uncert':>8}{'stable':>8}{'$':>8}")
    votes = {}
    for name, d in sorted(conds.items()):
        accs, f1s, unc = [], [], []
        for r, g in d.groupby('run'):
            m = gold.merge(g[['filename','behavior_label']], on='filename')
            if len(m) < 50: continue
            accs.append(accuracy_score(m.gold, m.behavior_label))
            _,_,f1,_ = precision_recall_fscore_support(m.gold, m.behavior_label, labels=LAB, zero_division=0)
            f1s.append(np.mean(f1)); unc.append((m.behavior_label=='Uncertain').mean())
        piv = d.pivot_table(index='filename', columns='run', values='behavior_label', aggfunc='first').dropna()
        stable = (piv.nunique(axis=1)==1).mean() if piv.shape[1] > 1 else np.nan
        vote = piv.mode(axis=1)[0].rename('vote').reset_index()
        votes[name] = gold.merge(vote, on='filename')
        n = len(gold.merge(d[d.run==d.run.min()][['filename','behavior_label']], on='filename'))
        print(f"  {name:<34}{n:>5}{np.mean(accs):>8.3f}{np.std(accs,ddof=1):>7.3f}"
              f"{np.mean(f1s):>9.3f}{np.mean(unc):>8.3f}{stable:>8.1%}{d.cost_usd.sum():>8.2f}")

    # ---- paired comparisons, majority-vote labels --------------------------
    print("\n" + "="*94)
    print("PAIRED DIFFERENCES  (same windows, majority vote of 3 runs, video-clustered bootstrap)")
    print("="*94)
    names = sorted(votes)
    base = 'gpt-5.6_5f_prompt_v2'
    if base in votes:
        for other in names:
            if other == base: continue
            j = votes[base][['filename','video','gold','vote']].merge(
                votes[other][['filename','vote']], on='filename', suffixes=('_a','_b'))
            obs = accuracy_score(j.gold, j.vote_b) - accuracy_score(j.gold, j.vote_a)
            dist = cluster_boot(j, lambda s: accuracy_score(s.gold, s.vote_b) - accuracy_score(s.gold, s.vote_a))
            lo, hi = np.percentile(dist, [2.5, 97.5])
            sig = "*" if (lo > 0 or hi < 0) else " "
            print(f"  {other:<34} minus {base.split('_')[0]:<10} {obs:+.3f}  [{lo:+.3f},{hi:+.3f}] {sig}")
    print("   * = 95% interval excludes zero")

    # ---- marginal accuracy with honest intervals ---------------------------
    print("\n" + "="*94)
    print("MARGINAL ACCURACY  (why you must not quote these as point estimates)")
    print("="*94)
    for name in names:
        j = votes[name]
        dist = cluster_boot(j, lambda s: accuracy_score(s.gold, s.vote))
        lo, hi = np.percentile(dist, [2.5, 97.5])
        print(f"  {name:<34}{accuracy_score(j.gold,j.vote):.3f}  clustered CI [{lo:.3f}, {hi:.3f}]  width {hi-lo:.3f}")

    # ---- triage ------------------------------------------------------------
    print("\n" + "="*94)
    print("TRIAGE  (accept LLM label above tau, human-review the rest)")
    print("="*94)
    print(f"  {'condition':<34}{'tau':>6}{'auto%':>8}{'auto acc':>10}{'final quality':>15}")
    for name, d in sorted(conds.items()):
        r0 = d[d.run == d.run.min()]
        m = gold.merge(r0[['filename','behavior_label','confidence']], on='filename')
        if len(m) < 50: continue
        best = None
        for tau in [round(0.5 + 0.05*i, 2) for i in range(11)]:
            a = m[m.confidence >= tau]
            if len(a) < 20: continue
            aacc = (a.behavior_label == a.gold).mean()
            if aacc >= 0.90:
                q = ((a.behavior_label==a.gold).sum() + (len(m)-len(a))) / len(m)
                best = (tau, len(a)/len(m), aacc, q); break
        if best:
            print(f"  {name:<34}{best[0]:>6.2f}{100*best[1]:>7.0f}%{best[2]:>10.3f}{100*best[3]:>14.1f}%")
        else:
            top = m[m.confidence >= m.confidence.quantile(0.75)]
            print(f"  {name:<34}{'--':>6}{'--':>8}{(top.behavior_label==top.gold).mean():>10.3f}"
                  f"{'never reaches 0.90':>15}")

if __name__ == '__main__':
    main()
