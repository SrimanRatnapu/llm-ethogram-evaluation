#!/usr/bin/env python3
"""Per-video accuracy dot plot: why marginal accuracies cannot rank models."""
import os as _os
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_ROOT = _os.path.dirname(_HERE) if _os.path.basename(_HERE) == 'scripts' else _HERE
DATA  = _os.path.join(_ROOT,'data') if _os.path.isdir(_os.path.join(_ROOT,'data')) else _ROOT
PAPER = _os.path.join(_ROOT,'paper') if _os.path.isdir(_os.path.join(_ROOT,'paper')) else _ROOT
def dpath(*q): return _os.path.join(DATA,*q)
def OUT(*q):
    t=_os.path.join(PAPER,*q); _os.makedirs(_os.path.dirname(t),exist_ok=True); return t
import json
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt

R = json.load(open(dpath('paper_numbers.json')))
pv = R['per_video_ref']
ref = R['conditions']['gpt-5.6_5f_prompt_v2']
lo, hi = ref['marginal_ci']; acc = ref['vote_acc']
base = R['baselines']['species_prior']['acc']

items = sorted(pv.items(), key=lambda kv: kv[1]['acc'])
col = {'elephants': '#B5651D', 'giraffes': '#C9A227', 'pandas': '#4A6FA5'}

fig, ax = plt.subplots(figsize=(7.2, 4.2))
ax.axhspan(lo, hi, color='0.88', zorder=0,
           label=f'pooled 95% CI (video-clustered): [{lo:.2f}, {hi:.2f}]')
ax.axhline(acc, color='0.35', lw=1.2, zorder=1, label=f'pooled accuracy {acc:.3f}')
ax.axhline(base, color='#B22222', lw=1.2, ls='--', zorder=1,
           label=f'constant per-species prior {base:.3f}')
for i, (v, d) in enumerate(items):
    ax.scatter(i, d['acc'], s=14*d['n'], color=col[d['sp']], alpha=.85,
               edgecolor='white', linewidth=.8, zorder=3)
ax.set_xticks(range(len(items)))
ax.set_xticklabels([v for v, _ in items], rotation=55, ha='right', fontsize=7)
ax.set_ylabel('accuracy on gold windows'); ax.set_ylim(-0.04, 1.06)
ax.set_xlabel('source video (sorted; marker area $\\propto$ windows)', fontsize=9)
for s in ('top','right'): ax.spines[s].set_visible(False)
h = [plt.Line2D([],[],marker='o',ls='',color=c,label=s) for s,c in col.items()]
l1 = ax.legend(handles=h, loc='upper left', fontsize=8, frameon=False, title='species')
l1.get_title().set_fontsize(8)
ax.add_artist(l1)
ax.legend(loc='lower right', fontsize=7.5, frameon=False)
plt.tight_layout(); plt.savefig(OUT('figures','per_video_accuracy.pdf'), dpi=200)
plt.savefig(OUT('figures','per_video_accuracy.png'), dpi=200)
print(f"wrote figures/per_video_accuracy.{{pdf,png}}  range {items[0][1]['acc']:.3f}-{items[-1][1]['acc']:.3f}")
