#!/usr/bin/env python3
"""Figures for the Level 2 paper, from data/clean_analysis.json and the released CSVs."""
import json, os, sys
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from analyze_benchmark import load, gold_set   # noqa: E402
R = json.load(open(ROOT / "data" / "clean_analysis.json"))
OUT = ROOT / "paper" / "figures"; OUT.mkdir(parents=True, exist_ok=True)
MODELS = ["GPT-5.6", "Opus 5", "Sonnet 5", "Haiku 4.5"]
SPC = {"elephants": "#B5651D", "giraffes": "#C9A227", "pandas": "#4A6FA5"}
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False})

# ---- Figure 1: per-video accuracy, four models -------------------------------------------
pv = pd.DataFrame(R["per_video"]); pv = pv.sort_values("GPT-5.6")
VMAP = {v: f"V{i+1}" for i, v in enumerate(sorted(pv.index))}; json.dump(VMAP, open(OUT.parent / "video_ids.json", "w"), indent=1)
fig, ax = plt.subplots(figsize=(7.2, 3.6))
x = np.arange(len(pv)); w = 0.2
for i, m in enumerate(MODELS):
    ax.bar(x + (i - 1.5) * w, pv[m], w, label=m, color=["#2b2b2b", "#6c757d", "#adb5bd", "#dee2e6"][i], edgecolor="none")
for xi, sp in zip(x, pv["sp"]):
    ax.plot([xi - 0.4, xi + 0.4], [-0.03, -0.03], color=SPC[sp], lw=3, solid_capstyle="butt")
ax.axhline(R["baselines"]["species_prior"]["acc"], color="#B22222", ls="--", lw=1, label="per-species prior")
ax.set_xticks(x); ax.set_xticklabels([f"{VMAP[v]} (n={int(n)})" for v, n in zip(pv.index, pv["n"])], rotation=60, ha="right", fontsize=7)
ax.set_ylim(-0.05, 1.05); ax.set_ylabel("accuracy on gold windows"); ax.set_xlabel("source video, sorted by GPT-5.6 accuracy; colour bar = species")
h = [plt.Line2D([], [], color=c, lw=3, label=s) for s, c in SPC.items()]
l1 = ax.legend(handles=h, loc="upper left", fontsize=7, frameon=False, title="species"); ax.add_artist(l1)
ax.legend(loc="upper center", fontsize=7, frameon=False, ncol=5, bbox_to_anchor=(0.5, 1.12))
plt.tight_layout(); plt.savefig(OUT / "fig1_per_video.pdf"); plt.savefig(OUT / "fig1_per_video.png", dpi=200); plt.close()

# ---- Figure 2: activity budgets by species -----------------------------------------------
gold, H = gold_set(); Hs = H.set_index("filename"); Hs["sp"] = Hs.index.str.split("_").str[0]
conds = {"GPT-5.6": "gpt-5.6_5f_prompt_v2", "Opus 5": "claude-opus-5_5f_prompt_v2", "Sonnet 5": "claude-sonnet-5_5f_prompt_v2", "Haiku 4.5": "claude-haiku-4-5_5f_prompt_v2"}
raters = {"Annotator 1": Hs.h1, "Annotator 2": Hs.h2}
for lab, n in conds.items():
    d = load(str(ROOT / "data" / "labels_multimodel" / f"{n}.csv"))
    raters[lab] = d.pivot_table(index="filename", columns="run", values="behavior_label", aggfunc="first").mode(axis=1)[0].reindex(Hs.index)
ORDER = ["Feeding", "Resting", "Locomotion", "ObjectInteraction", "Social", "OutOfFrame", "Uncertain"]
COL = {"Feeding": "#4A6FA5", "Resting": "#8FB8DE", "Locomotion": "#C9A227", "ObjectInteraction": "#B5651D", "Social": "#7A9E7E", "OutOfFrame": "#BBBBBB", "Uncertain": "#E0E0E0"}
fig, axes = plt.subplots(1, 3, figsize=(7.2, 3.0), sharey=True)
for ax, sp in zip(axes, ["elephants", "giraffes", "pandas"]):
    idx = Hs.index[Hs.sp == sp]
    bottoms = np.zeros(len(raters))
    for lab in ORDER:
        vals = [float((r.reindex(idx) == lab).mean()) for r in raters.values()]
        ax.bar(range(len(raters)), vals, bottom=bottoms, color=COL[lab], label=lab, width=0.7, edgecolor="white", linewidth=0.4)
        bottoms += vals
    ax.set_xticks(range(len(raters))); ax.set_xticklabels(list(raters), rotation=60, ha="right", fontsize=7)
    ax.set_title(sp, fontsize=9); ax.set_ylim(0, 1)
axes[0].set_ylabel("share of windows")
hh, ll = axes[0].get_legend_handles_labels()
fig.legend(hh, ll, loc="upper center", ncol=7, fontsize=6.5, frameon=False, bbox_to_anchor=(0.5, 1.02))
plt.tight_layout(rect=(0, 0, 1, 0.94)); plt.savefig(OUT / "fig2_budgets.pdf"); plt.savefig(OUT / "fig2_budgets.png", dpi=200); plt.close()

# ---- Figure 3: relabel arms, elephant cell and ObjectInteraction recall ------------------
fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.8))
x = np.arange(len(MODELS)); w = 0.27
for ax, key, ylab in [(axes[0], "elephant_F_to_OI", "elephant Feeding read as ObjInt (windows)"), (axes[1], "OI_recall", "ObjectInteraction recall")]:
    orig = [R["relabel"][m]["blind"][key][0] for m in MODELS]
    a = [R["relabel"][m]["blind"][key][1] for m in MODELS]
    c = [R["relabel"][m]["husbandry"][key][1] for m in MODELS]
    ax.bar(x - w, orig, w, label="original label", color="#2b2b2b")
    ax.bar(x, a, w, label="arm A: note only", color="#adb5bd")
    ax.bar(x + w, c, w, label="arm C: note + husbandry text", color="#B5651D")
    ax.set_xticks(x); ax.set_xticklabels(MODELS, fontsize=8); ax.set_ylabel(ylab, fontsize=8)
axes[0].legend(fontsize=6.5, frameon=False, loc="upper right")
plt.tight_layout(); plt.savefig(OUT / "fig3_relabel.pdf"); plt.savefig(OUT / "fig3_relabel.png", dpi=200); plt.close()
print("wrote", sorted(p.name for p in OUT.iterdir()))
