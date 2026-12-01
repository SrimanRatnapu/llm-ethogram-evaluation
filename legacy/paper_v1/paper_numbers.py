#!/usr/bin/env python3
"""Single source of truth for every number in the paper.

Emits paper_numbers.json (machine-checkable) and paper_numbers.txt (readable).
Nothing in main.tex should be typed by hand that is not in here.
"""
import json, glob, os, re
import numpy as np, pandas as pd
from sklearn.metrics import (accuracy_score, f1_score, cohen_kappa_score,
                             precision_recall_fscore_support, confusion_matrix)
from analyze_benchmark import load, cluster_boot, LAB, EX, dpath, DATA, _ROOT

REF   = 'gpt-5.6_5f_prompt_v2'
ORDER = LAB + ['OutOfFrame', 'Uncertain']
B     = 3000
R     = {}                                     # results dict -> json

def vid(s):  return s.str.extract(r'_yt-?(.+?)_t\d{6}-')[0]
def spec(s): return s.str.split('_').str[0]
def ci(b):   return [float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))]
def pval(b):
    b = np.asarray(b)
    return float(min(1.0, max(2*min((b >= 0).mean(), (b <= 0).mean()), 1/len(b))))

# ---------------------------------------------------------------- annotators
h1, h2 = load(dpath('HumanAnnotator1.csv')), load(dpath('HumanAnnotator2.csv'))
H = (h1[['filename','behavior_label']].rename(columns={'behavior_label':'h1'})
     .merge(h2[['filename','behavior_label']].rename(columns={'behavior_label':'h2'}), on='filename'))
H['video'], H['sp'] = vid(H.filename), spec(H.filename)

R['human'] = {
    'n': len(H), 'agree': int((H.h1 == H.h2).sum()),
    'kappa': float(cohen_kappa_score(H.h1, H.h2)),
    'kappa_ci': ci(cluster_boot(H, lambda s: cohen_kappa_score(s.h1, s.h2), B=B)),
    'n_disagree': int((H.h1 != H.h2).sum()),
}
# per-class human disagreement rate (base-rate corrected)
dr = {}
for c in ORDER:
    inv = H[(H.h1 == c) | (H.h2 == c)]
    if len(inv): dr[c] = {'involved': len(inv), 'disagree': int((inv.h1 != inv.h2).sum()),
                          'rate': float((inv.h1 != inv.h2).mean())}
R['human']['per_class_disagreement'] = dr

# ---------------------------------------------------------------- gold + corpus
gold = H[(H.h1 == H.h2) & ~H.h1.isin(EX)][['filename','video','sp','h1']].rename(columns={'h1':'gold'}).copy()
R['corpus'] = {
    'windows_total': len(H), 'videos': int(H.video.nunique()),
    'species_windows': H.sp.value_counts().to_dict(),
    'gold_n': len(gold), 'gold_videos': int(gold.video.nunique()),
    'excluded_disagree': R['human']['n_disagree'],
    'excluded_consensus_ex': int(((H.h1 == H.h2) & H.h1.isin(EX)).sum()),
}
R['gold_classes'] = {c: {'n': int((gold.gold == c).sum()),
                         'videos': int(gold[gold.gold == c].video.nunique()),
                         'species': gold[gold.gold == c].sp.value_counts().to_dict()}
                     for c in LAB}

# ---------------------------------------------------------------- clustering
def lag1(df, col):
    hit = tot = 0
    for _, g in df.sort_values('filename').groupby('video'):
        v = g[col].tolist()
        hit += sum(a == b for a, b in zip(v, v[1:])); tot += len(v)-1
    return hit/tot
p_bar = (gold.gold.value_counts(normalize=True)**2).sum()
sizes = gold.groupby('video').size()
# ICC via one-way ANOVA on the 0/1 "matches video modal label" indicator is fragile;
# use the design-effect form deff = 1 + (m_bar - 1) * ICC with ICC from accuracy residuals
def deff_for(pred):
    g = gold.assign(ok=(pred.values == gold.gold.values).astype(float))
    m = g.groupby('video').ok.agg(['mean','count'])
    k, N = len(m), len(g); mbar = N/k
    p = g.ok.mean()
    msb = (m['count']*(m['mean']-p)**2).sum()/(k-1)
    msw = sum(((g[g.video==v].ok - m.loc[v,'mean'])**2).sum() for v in m.index)/(N-k)
    m0 = (N - (m['count']**2).sum()/N)/(k-1)
    icc = max(0.0, (msb-msw)/(msb+(m0-1)*msw))
    return float(icc), float(1+(mbar-1)*icc), float(mbar)

R['clustering'] = {
    'lag1_h1': float(lag1(H,'h1')), 'lag1_h2': float(lag1(H,'h2')),
    'lag1_gold': float(lag1(gold,'gold')), 'chance_same': float(p_bar),
    'windows_per_video_min': int(sizes.min()), 'windows_per_video_max': int(sizes.max()),
}

# ---------------------------------------------------------------- baselines
gold['maj'] = gold.gold.value_counts().index[0]
mp_full = gold.groupby('sp').gold.agg(lambda s: s.mode()[0]).to_dict()
lo = {}
for v in gold.video.unique():                                  # leave-one-video-out
    m = gold[gold.video != v].groupby('sp').gold.agg(lambda s: s.mode()[0]).to_dict()
    for _, r in gold[gold.video == v].iterrows(): lo[r.filename] = m.get(r.sp)
gold['spb'] = gold.filename.map(lo)

def metrics(y, p):
    return {'acc': float(accuracy_score(y,p)),
            'macro_f1': float(f1_score(y,p,labels=LAB,average='macro',zero_division=0)),
            'kappa': float(cohen_kappa_score(y,p))}
R['baselines'] = {
    'majority': {**metrics(gold.gold, gold.maj), 'label': gold.maj.iloc[0]},
    'species_prior': {**metrics(gold.gold, gold.spb), 'mapping': mp_full,
                      'fit': 'leave-one-video-out'},
}
R['clustering']['icc'], R['clustering']['design_effect'], R['clustering']['mean_cluster'] = deff_for(gold.spb)
R['clustering']['effective_n'] = float(len(gold)/R['clustering']['design_effect'])

# ---------------------------------------------------------------- conditions
conds, meta = {}, {}
for f in sorted(glob.glob(dpath('labels_multimodel','*.csv'))):
    if os.path.getsize(f) == 0: continue
    d = load(f)
    if 'run' not in d: d['run'] = 1
    n = os.path.basename(f)[:-4]; conds[n] = d
    meta[n] = {'rows': len(d), 'runs': int(d.run.nunique()), 'cost': round(float(d.cost_usd.sum()), 2)}

def vote(d):
    piv = d.pivot_table(index='filename', columns='run', values='behavior_label', aggfunc='first')
    piv = piv.dropna()
    lab = piv.mode(axis=1)[0]
    stab = float((piv.nunique(axis=1) == 1).mean())
    unan = piv.nunique(axis=1) == 1
    return (pd.DataFrame({'filename': piv.index, 'lab': lab.values, 'unan': unan.values}), stab)

R['conditions'] = {}
V = {}
for n, d in conds.items():
    per = []
    for r, g in d.groupby('run'):
        j = gold.merge(g[['filename','behavior_label']], on='filename')
        per.append((accuracy_score(j.gold,j.behavior_label),
                    f1_score(j.gold,j.behavior_label,labels=LAB,average='macro',zero_division=0)))
    per = np.array(per)
    vv, stab = vote(d); V[n] = gold.merge(vv, on='filename')
    j = V[n]
    att = j[~j.lab.isin(EX)]
    R['conditions'][n] = {
        **meta[n],
        'acc_mean_runs': float(per[:,0].mean()), 'acc_sd_runs': float(per[:,0].std(ddof=1)),
        'macro_f1_mean_runs': float(per[:,1].mean()),
        'stability': stab,
        'uncertain_rate': float(j.lab.isin(EX).mean()),
        'vote_acc': float(accuracy_score(j.gold,j.lab)),
        'vote_macro_f1': float(f1_score(j.gold,j.lab,labels=LAB,average='macro',zero_division=0)),
        'vote_kappa': float(cohen_kappa_score(j.gold,j.lab)),
        'acc_attempted': float(accuracy_score(att.gold,att.lab)) if len(att) else None,
        'marginal_ci': ci(cluster_boot(j, lambda s: accuracy_score(s.gold,s.lab), B=B)),
    }

# ---------------------------------------------------------------- paired (family = v2 only)
ref = V[REF].rename(columns={'lab':'ref'})[['filename','ref']]
fam = [c for c in conds if c.endswith('v2') and c != REF]
rows = []
for c in fam:
    j = V[c].merge(ref, on='filename')
    st = lambda s: (s.lab==s.gold).mean() - (s.ref==s.gold).mean()
    b = cluster_boot(j, st, B=B)
    rows.append({'condition': c, 'delta': float(st(j)), 'ci': ci(b), 'p': pval(b)})
rows.sort(key=lambda r: r['p'])
for i, r in enumerate(rows): r['holm_p'] = float(min(1, (len(rows)-i)*r['p']))
R['paired_v2_family'] = rows

# v1 conditions reported separately (natural experiment, not benchmark factor)
R['paired_v1_supplementary'] = []
for c in [x for x in conds if x.endswith('v1')]:
    j = V[c].merge(ref, on='filename')
    st = lambda s: (s.lab==s.gold).mean() - (s.ref==s.gold).mean()
    b = cluster_boot(j, st, B=B)
    R['paired_v1_supplementary'].append({'condition': c, 'delta': float(st(j)), 'ci': ci(b), 'p': pval(b)})

# ---------------------------------------------------------------- within-model prompt effect
R['prompt_effect'] = {}
for base, v1n, v2n in [('gpt-5.6','gpt-5.6_5f_prompt_v1','gpt-5.6_5f_prompt_v2'),
                       ('claude-opus-5','claude-opus-5_5f_prompt_v1','claude-opus-5_5f_prompt_v2')]:
    a = V[v1n].rename(columns={'lab':'v1'})[['filename','v1']]
    j = V[v2n].merge(a, on='filename')
    st = lambda s: (s.v1==s.gold).mean() - (s.lab==s.gold).mean()      # v1 minus v2
    b = cluster_boot(j, st, B=B)
    R['prompt_effect'][base] = {'delta_v1_minus_v2': float(st(j)), 'ci': ci(b), 'p': pval(b),
                                'correct_v1': int((j.v1==j.gold).sum()),
                                'correct_v2': int((j.lab==j.gold).sum()), 'n': len(j)}

# ---------------------------------------------------------------- best model vs species baseline
j = V[REF]
R['vs_species_baseline'] = {}
for name, fn in [
    ('accuracy',  lambda s: accuracy_score(s.gold,s.lab)-accuracy_score(s.gold,s.spb)),
    ('macro_f1',  lambda s: f1_score(s.gold,s.lab,labels=LAB,average='macro',zero_division=0)
                           -f1_score(s.gold,s.spb,labels=LAB,average='macro',zero_division=0)),
    ('kappa',     lambda s: cohen_kappa_score(s.gold,s.lab)-cohen_kappa_score(s.gold,s.spb))]:
    b = cluster_boot(j, fn, B=B)
    R['vs_species_baseline'][name] = {'delta': float(fn(j)), 'ci': ci(b), 'p': pval(b)}

# ---------------------------------------------------------------- per class / confusion / species
p, r_, f1_, s_ = precision_recall_fscore_support(j.gold, j.lab, labels=LAB, zero_division=0)
R['per_class_ref'] = {c: {'n': int(s_[i]), 'videos': R['gold_classes'][c]['videos'],
                          'prec': float(p[i]), 'rec': float(r_[i]), 'f1': float(f1_[i])}
                      for i, c in enumerate(LAB)}
R['per_class_ref']['macro'] = {'prec': float(p.mean()), 'rec': float(r_.mean()), 'f1': float(f1_.mean()),
                               'n': int(s_.sum())}
cm = confusion_matrix(j.gold, j.lab, labels=ORDER)
R['confusion_ref'] = {'order': ORDER, 'matrix': cm.tolist(),
                      'total_errors': int((j.gold != j.lab).sum())}
R['per_species_ref'] = {}
for sp, g in j.groupby('sp'):
    b = cluster_boot(g, lambda s: accuracy_score(s.gold,s.lab), B=B)
    R['per_species_ref'][sp] = {'n': len(g), 'acc': float(accuracy_score(g.gold,g.lab)), 'ci': ci(b)}

# ---------------------------------------------------------------- F->OI
R['foi'] = {}
for n in conds:
    jj = V[n]
    e = int(((jj.gold=='Feeding') & (jj.lab=='ObjectInteraction')).sum())
    tot = int((jj.gold != jj.lab).sum())
    R['foi'][n] = {'errors': e, 'total_errors': tot, 'pct_of_errors': float(e/tot) if tot else 0.0}
jr = V[REF]
fo = jr[(jr.gold=='Feeding') & (jr.lab=='ObjectInteraction')]
R['foi_ref_detail'] = {
    'by_species': fo.sp.value_counts().to_dict(),
    'by_video': fo.video.value_counts().to_dict(),
    'feeding_by_species': jr[jr.gold=='Feeding'].sp.value_counts().to_dict(),
    'rate_by_species': {sp: float(((g.gold=='Feeding')&(g.lab=='ObjectInteraction')).sum()
                                  / max((g.gold=='Feeding').sum(),1))
                        for sp, g in jr.groupby('sp')},
}
b = cluster_boot(jr, lambda s: ((s.gold=='Feeding')&(s.lab=='ObjectInteraction')).sum()
                              / max((s.gold=='Feeding').sum(),1), B=B)
R['foi_ref_detail']['rate'] = float(((jr.gold=='Feeding')&(jr.lab=='ObjectInteraction')).sum()
                                    / (jr.gold=='Feeding').sum())
R['foi_ref_detail']['rate_ci'] = ci(b)

# ---------------------------------------------------------------- triage
tr = []
d = conds[REF]
conf = d.groupby('filename').confidence.mean()
jt = V[REF].assign(conf=V[REF].filename.map(conf))
for t in [0.0,0.70,0.80,0.90,0.95]:
    k = jt[jt.conf >= t]
    if len(k) < 10: continue
    b = cluster_boot(k, lambda s: accuracy_score(s.gold,s.lab), B=B)
    tr.append({'tau': t, 'coverage': float(len(k)/len(jt)), 'acc': float(accuracy_score(k.gold,k.lab)),
               'ci': ci(b)})
R['triage_conf'] = tr
u = jt[jt.unan]; nu = jt[~jt.unan]
bu = cluster_boot(u, lambda s: accuracy_score(s.gold,s.lab), B=B)
R['triage_ensemble'] = {
    'unanimous': {'coverage': float(len(u)/len(jt)), 'acc': float(accuracy_score(u.gold,u.lab)), 'ci': ci(bu)},
    'split':     {'coverage': float(len(nu)/len(jt)), 'acc': float(accuracy_score(nu.gold,nu.lab))},
}
R['conf_dist_ref'] = {'median': float(jt.conf.median()), 'min': float(jt.conf.min()),
                      'mean': float(jt.conf.mean())}
R['conf_dist_by_model'] = {n: {'median': float(conds[n].groupby('filename').confidence.mean().median()),
                               'min': float(conds[n].groupby('filename').confidence.mean().min())}
                           for n in conds}

# ---------------------------------------------------------------- LOVO
lv = []
for v in jr.video.unique():
    g = jr[jr.video != v]; lv.append(accuracy_score(g.gold, g.lab))
R['lovo_ref'] = {'min': float(min(lv)), 'max': float(max(lv))}
R['per_video_ref'] = {v: {'n': len(g), 'acc': float(accuracy_score(g.gold,g.lab)), 'sp': g.sp.iloc[0]}
                      for v, g in jr.groupby('video')}

# ---------------------------------------------------------------- emit
R['total_cost'] = round(sum(m['cost'] for m in meta.values()), 2)
json.dump(R, open(dpath('paper_numbers.json'),'w'), indent=1, sort_keys=True)
print(json.dumps({k: R[k] for k in
      ['human','corpus','baselines','clustering','vs_species_baseline','total_cost']}, indent=1))
