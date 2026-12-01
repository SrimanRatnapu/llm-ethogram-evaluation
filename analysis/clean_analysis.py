#!/usr/bin/env python3
"""Clean, end-to-end analysis on the data as it stands. No API calls, no video.

Design decisions (see analysis/CLEAN_ANALYSIS.md):
  * Primary evaluation set: Gold-319 (both humans agree, label not OutOfFrame/Uncertain).
  * Primary model set: the four models at 5 frames, prompt v2. Prompt v1 conditions are dropped.
  * Frame ablation (GPT-5.6 1/3/5 frames) is the only secondary ablation.
  * Model label per window = majority of 3 runs; per-run spread reported separately.
  * Relabel arms used: blind (A) and husbandry (C). Species arm is dropped.
  * Every interval is a 3000-replicate percentile bootstrap over the 14 source videos.
  * Every model comparison is paired on identical windows.
Writes data/clean_analysis.json.
"""
import glob, json, os, re, sys
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.metrics import accuracy_score, f1_score, cohen_kappa_score, roc_auc_score, confusion_matrix

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from analyze_benchmark import load, gold_set, cluster_boot, LAB, EX, dpath   # noqa: E402

pd.set_option("display.width", 250)
B = 3000
MAIN = {"gpt-5.6_5f_prompt_v2": "GPT-5.6", "claude-opus-5_5f_prompt_v2": "Opus 5",
        "claude-sonnet-5_5f_prompt_v2": "Sonnet 5", "claude-haiku-4-5_5f_prompt_v2": "Haiku 4.5"}
FRAMES = {"gpt-5.6_1f_prompt_v2": 1, "gpt-5.6_3f_prompt_v2": 3, "gpt-5.6_5f_prompt_v2": 5}
REF = "gpt-5.6_5f_prompt_v2"
ALL7 = LAB + ["OutOfFrame", "Uncertain"]
R = {}

def ci(b): return [round(float(np.percentile(b, 2.5)), 3), round(float(np.percentile(b, 97.5)), 3)]
def pval(b):
    b = np.asarray(b); return float(min(1.0, max(2 * min((b >= 0).mean(), (b <= 0).mean()), 1 / len(b))))
def acc(s, c="m"): return accuracy_score(s.gold, s[c])
def mf1(s, c="m"): return f1_score(s.gold, s[c], labels=LAB, average="macro", zero_division=0)
def kap(s, c="m"): return cohen_kappa_score(s.gold, s[c])
def sec(t): print("\n" + "=" * 100 + f"\n{t}\n" + "=" * 100)

# ------------------------------------------------------------------ data
gold, H = gold_set()
H["video"] = H.filename.str.extract(r"_yt-?(.+?)_t\d{6}-")[0]; H["sp"] = H.filename.str.split("_").str[0]
G = gold.set_index("filename"); G["sp"] = G.index.str.split("_").str[0]
conds = {os.path.basename(f)[:-4]: load(f) for f in sorted(glob.glob(dpath("labels_multimodel", "*.csv")))}
for d in conds.values(): d["notes"] = d.notes.fillna("").astype(str).str.strip()
def vote(d, col="behavior_label"):
    piv = d.pivot_table(index="filename", columns="run", values=col, aggfunc="first")
    return piv.mode(axis=1)[0], float((piv.nunique(axis=1) == 1).mean())
V, STAB = {}, {}
for n, d in conds.items(): V[n], STAB[n] = vote(d)
def J(n): return G.join(V[n].rename("m")).dropna()

# ------------------------------------------------------------------ A. corpus and humans
sec("A. CORPUS AND HUMAN RELIABILITY")
print(pd.crosstab(H.sp, H.h1, margins=True))
kb = cluster_boot(H, lambda s: cohen_kappa_score(s.h1, s.h2), B=B)
R["human"] = {"n": len(H), "agree": int((H.h1 == H.h2).sum()), "kappa": round(cohen_kappa_score(H.h1, H.h2), 3), "kappa_ci": ci(kb)}
R["corpus"] = {"videos": int(H.video.nunique()), "gold_n": len(G),
               "gold_by_class": G.gold.value_counts().to_dict(),
               "gold_videos_by_class": G.groupby("gold").video.nunique().to_dict(),
               "gold_by_species_class": {sp: g.gold.value_counts().to_dict() for sp, g in G.groupby("sp")}}
print(f"\nhuman kappa {R['human']['kappa']} CI {R['human']['kappa_ci']}; gold n={len(G)}; videos per class {R['corpus']['gold_videos_by_class']}")

# ------------------------------------------------------------------ B. main benchmark
sec("B. MAIN BENCHMARK: 4 models, 5 frames, prompt v2, majority of 3 runs, Gold-319")
rows = []
for n, lab in MAIN.items():
    j = J(n); per = []
    for r, g in conds[n].groupby("run"):
        jj = G.join(g.set_index("filename").behavior_label.rename("m")).dropna(); per.append(acc(jj))
    rows.append({"model": lab, "acc": round(acc(j), 3), "acc_ci": ci(cluster_boot(j, acc, B=B)),
                 "run_sd": round(float(np.std(per, ddof=1)), 3), "macro_f1": round(mf1(j), 3),
                 "mf1_ci": ci(cluster_boot(j, mf1, B=B)), "kappa": round(kap(j), 3),
                 "uncertain": round(float(j.m.isin(EX).mean()), 3), "stable": round(STAB[n], 3),
                 "usd_per_1000": round(float(conds[n].cost_usd.mean() * 1000), 2)})
R["main"] = rows; print(pd.DataFrame(rows).to_string(index=False))

# baselines
G["maj"] = G.gold.value_counts().index[0]
lo = {}
for v in G.video.unique():
    m = G[G.video != v].groupby("sp").gold.agg(lambda s: s.mode()[0]).to_dict()
    for fn, r in G[G.video == v].iterrows(): lo[fn] = m[r.sp]
G["spb"] = pd.Series(lo)
R["baselines"] = {"majority": {"acc": round(accuracy_score(G.gold, G.maj), 3), "macro_f1": round(f1_score(G.gold, G.maj, labels=LAB, average="macro", zero_division=0), 3)},
                  "species_prior": {"acc": round(accuracy_score(G.gold, G.spb), 3), "macro_f1": round(f1_score(G.gold, G.spb, labels=LAB, average="macro", zero_division=0), 3),
                                    "kappa": round(cohen_kappa_score(G.gold, G.spb), 3)}}
print("\nbaselines:", R["baselines"])
# paired: each model vs species prior, and vs GPT-5.6
print("\npaired deltas (model minus species prior), clustered:")
R["vs_prior"] = {}
for n, lab in MAIN.items():
    j = J(n)
    out = {}
    for name, fn in [("acc", lambda s: acc(s) - accuracy_score(s.gold, s.spb)),
                     ("macro_f1", lambda s: mf1(s) - f1_score(s.gold, s.spb, labels=LAB, average="macro", zero_division=0))]:
        b = cluster_boot(j, fn, B=B); out[name] = {"delta": round(fn(j), 3), "ci": ci(b), "p": round(pval(b), 4)}
    R["vs_prior"][lab] = out; print(f"  {lab:<10} {out}")
print("\npaired deltas (model minus GPT-5.6), clustered, Holm over 3:")
ref = J(REF).m.rename("ref"); pr = []
for n, lab in MAIN.items():
    if n == REF: continue
    j = J(n).join(ref); fn = lambda s: acc(s) - accuracy_score(s.gold, s.ref)
    b = cluster_boot(j, fn, B=B); pr.append({"model": lab, "delta": round(fn(j), 3), "ci": ci(b), "p": pval(b)})
pr.sort(key=lambda r: r["p"])
for i, r in enumerate(pr): r["holm_p"] = round(min(1, (len(pr) - i) * r["p"]), 4); r["p"] = round(r["p"], 4)
R["vs_ref"] = pr; print(pd.DataFrame(pr).to_string(index=False))

# ------------------------------------------------------------------ C. frame ablation
sec("C. FRAME ABLATION (GPT-5.6, prompt v2), paired vs 5 frames")
R["frames"] = []
for n, k in FRAMES.items():
    j = J(n).join(ref); fn = lambda s: acc(s) - accuracy_score(s.gold, s.ref)
    b = cluster_boot(j, fn, B=B)
    R["frames"].append({"frames": k, "acc": round(acc(j), 3), "macro_f1": round(mf1(j), 3), "delta_vs_5f": round(fn(j), 3), "ci": ci(b), "stable": round(STAB[n], 3), "usd_per_1000": round(float(conds[n].cost_usd.mean() * 1000), 2)})
print(pd.DataFrame(R["frames"]).to_string(index=False))

# ------------------------------------------------------------------ D. rater structure
sec("D. RATER STRUCTURE: kappa among 2 humans and 4 models, all 348 windows")
Hs = H.set_index("filename")
raters = {"human1": Hs.h1, "human2": Hs.h2, **{lab: V[n].reindex(Hs.index) for n, lab in MAIN.items()}}
names = list(raters)
K = pd.DataFrame([[cohen_kappa_score(raters[a], raters[b]) for b in names] for a in names], index=names, columns=names)
print(K.round(2).to_string())
mods = list(MAIN.values()); good = [m for m in mods if m != "Haiku 4.5"]
def mm_minus_mh(s):
    idx = s.index; rr = {k: v.reindex(idx) for k, v in raters.items()}
    mm = np.mean([cohen_kappa_score(rr[a], rr[b]) for i, a in enumerate(good) for b in good[i + 1:]])
    mh = np.mean([cohen_kappa_score(rr[a], rr[h]) for a in good for h in ("human1", "human2")])
    return mm - mh
HH = Hs.copy(); HH["video"] = H.set_index("filename").video
b = cluster_boot(HH.reset_index(), lambda s: mm_minus_mh(s.set_index("filename")), B=B)
R["rater"] = {"kappa_matrix": K.round(3).to_dict(),
              "mean_model_model_excl_haiku": round(float(np.mean([K.loc[a, b] for i, a in enumerate(good) for b in good[i + 1:]])), 3),
              "mean_model_human_excl_haiku": round(float(np.mean([K.loc[a, h] for a in good for h in ("human1", "human2")])), 3),
              "diff_ci": ci(b)}
print(f"\nmean model-model kappa (GPT, Opus, Sonnet) {R['rater']['mean_model_model_excl_haiku']} vs mean model-human {R['rater']['mean_model_human_excl_haiku']}; difference CI {R['rater']['diff_ci']}")
# run-to-run
R["run_kappa"] = {}
for n, lab in MAIN.items():
    piv = conds[n].pivot_table(index="filename", columns="run", values="behavior_label", aggfunc="first")
    R["run_kappa"][lab] = round(float(np.mean([cohen_kappa_score(piv[a], piv[b]) for a, b in [(1, 2), (1, 3), (2, 3)]])), 3)
print("run-to-run kappa:", R["run_kappa"])

# ------------------------------------------------------------------ E. where the disagreement is
sec("E. WHERE: species, videos, and two boundary cells")
R["per_species"] = {}
for n, lab in MAIN.items():
    j = J(n); R["per_species"][lab] = {}
    for sp, g in j.groupby("sp"):
        R["per_species"][lab][sp] = {"n": len(g), "acc": round(acc(g), 3), "ci": ci(cluster_boot(g, acc, B=B))}
print(pd.DataFrame({lab: {sp: f"{v['acc']:.2f} {v['ci']}" for sp, v in d.items()} for lab, d in R["per_species"].items()}).to_string())
pv = pd.DataFrame({lab: J(n).groupby("video").apply(lambda g: acc(g), include_groups=False) for n, lab in MAIN.items()})
pv["sp"] = G.groupby("video").sp.first(); pv["n"] = G.groupby("video").size()
print("\nper-video accuracy:"); print(pv.round(2).sort_values("GPT-5.6").to_string())
R["per_video"] = pv.round(3).to_dict()
R["per_video_spearman"] = round(float(pv[mods].corr("spearman").where(~np.eye(4, dtype=bool)).stack().mean()), 3)
# confusion for the reference
cm = confusion_matrix(J(REF).gold, J(REF).m, labels=ALL7)
R["confusion_ref"] = {"order": ALL7, "matrix": cm.tolist()}
print("\nconfusion GPT-5.6 (rows gold, cols model):"); print(pd.DataFrame(cm, index=LAB + ["OoF*", "Unc*"], columns=ALL7).loc[LAB].to_string())
# boundary cells per model
R["cells"] = {}
for n, lab in MAIN.items():
    j = J(n); ef = j[(j.sp == "elephants") & (j.gold == "Feeding")]; gf = j[(j.sp == "giraffes") & (j.gold == "Feeding")]
    errs = int((j.gold != j.m).sum())
    R["cells"][lab] = {"total_errors": errs,
                       "elephant_F_to_OI": int((ef.m == "ObjectInteraction").sum()), "elephant_F_n": len(ef),
                       "giraffe_F_to_UncOrRest": int(gf.m.isin(["Uncertain", "Resting"]).sum()), "giraffe_F_n": len(gf),
                       "share_of_errors_in_two_cells": round((int((ef.m == "ObjectInteraction").sum()) + int(gf.m.isin(["Uncertain", "Resting"]).sum())) / errs, 3)}
print("\nboundary cells:"); print(pd.DataFrame(R["cells"]).T.to_string())

# ------------------------------------------------------------------ F. relabel from notes
sec("F. NOTES-ONLY RELABEL (Opus 5 reader): arms A (blind) and C (husbandry)")
rel = {a: pd.read_csv(ROOT / "data" / "relabel_from_notes" / f"{a}_claude-opus-5.csv") for a in ("blind", "husbandry")}
R["relabel"] = {}
feeder = re.compile(r"\b(?:ball|barrel|box|fixture|hanging|feeder|net|rack)\b", re.I)
for n, lab in MAIN.items():
    d = conds[n]; R["relabel"][lab] = {}
    for a, r in rel.items():
        m = d.merge(r[["species", "note", "behavior_label"]].rename(columns={"note": "notes", "behavior_label": "relab"}), on=["species", "notes"])
        suff = float((m.relab == m.behavior_label).mean())
        vn, _ = vote(m, "relab"); j = G.join(V[n].rename("m")).join(vn.rename("new")).dropna()
        fn = lambda s: accuracy_score(s.gold, s.new) - accuracy_score(s.gold, s.m); b = cluster_boot(j, fn, B=B)
        wr = Hs.join(V[n].rename("m")).join(vn.rename("new")).dropna()
        ef = j[(j.sp == "elephants") & (j.gold == "Feeding")]; oi = j[j.gold == "ObjectInteraction"]
        R["relabel"][lab][a] = {"sufficiency": round(suff, 3), "writer_reader_kappa_348": round(cohen_kappa_score(wr.m, wr.new), 3),
                                "kappa_h1_writer": round(cohen_kappa_score(wr.h1, wr.m), 3), "kappa_h1_reader": round(cohen_kappa_score(wr.h1, wr.new), 3),
                                "acc_orig": round(acc(j), 3), "acc_new": round(accuracy_score(j.gold, j.new), 3), "delta": round(fn(j), 3), "ci": ci(b),
                                "mf1_orig": round(mf1(j), 3), "mf1_new": round(f1_score(j.gold, j.new, labels=LAB, average="macro", zero_division=0), 3),
                                "elephant_F_to_OI": [int((ef.m == "ObjectInteraction").sum()), int((ef.new == "ObjectInteraction").sum())],
                                "OI_recall": [round(float((oi.m == "ObjectInteraction").mean()), 2), round(float((oi.new == "ObjectInteraction").mean()), 2)],
                                "uncertain_rate": [round(float(j.m.eq("Uncertain").mean()), 3), round(float(j.new.eq("Uncertain").mean()), 3)]}
    print(lab); print(pd.DataFrame(R["relabel"][lab]).to_string())
# feeder-note crosstab on reference, husbandry arm
d = conds[REF]; m = d.merge(rel["husbandry"][["species", "note", "behavior_label"]].rename(columns={"note": "notes", "behavior_label": "relab"}), on=["species", "notes"])
jj = G.join(m.set_index("filename")[["notes", "behavior_label", "relab"]], how="inner")
jj = jj[(jj.sp == "elephants") & jj.notes.str.contains(feeder) & jj.gold.isin(["Feeding", "ObjectInteraction"])]
ct = pd.crosstab(jj.gold, jj.relab); R["relabel"]["feeder_note_crosstab_ref_husbandry"] = ct.to_dict()
print("\nGPT-5.6 elephant notes naming a feeder-like object, reader label under arm C (per-run rows):"); print(ct.to_string())

# ------------------------------------------------------------------ G. activity budgets
sec("G. USE-CASE: ACTIVITY BUDGETS, per-video total variation distance to annotator 1")
def budget(lbl, vid): return pd.crosstab(vid, lbl, normalize="index")
def tvd_rows(a, b):
    a, b = a.align(b, fill_value=0); return 0.5 * (a - b).abs().sum(axis=1)
hb = budget(Hs.h1, H.set_index("filename").video)
R["budget"] = {}
def tvd_stat(lbl):
    def f(s):
        vids = s.video.unique(); t = tvd_rows(hb.loc[vids], budget(lbl.reindex(s.filename), s.video.values)); return t.mean()
    return f
for name, lbl in [("human2", Hs.h2)] + [(lab, V[n].reindex(Hs.index)) for n, lab in MAIN.items()]:
    t = tvd_rows(hb, budget(lbl, H.set_index("filename").video))
    b = cluster_boot(H, tvd_stat(lbl), B=B)
    R["budget"][name] = {"mean_tvd": round(float(t.mean()), 3), "ci": ci(b), "median": round(float(t.median()), 3), "max": round(float(t.max()), 3)}
print(pd.DataFrame(R["budget"]).T.to_string())
sb = pd.crosstab(Hs.sp, Hs.h1, normalize="index").round(2); print("\nspecies budgets, human1:"); print(sb.to_string())
print("species budgets, GPT-5.6:"); print(pd.crosstab(Hs.sp, V[REF].reindex(Hs.index), normalize="index").round(2).to_string())

# ------------------------------------------------------------------ H. calibration
sec("H. CALIBRATION of self-reported confidence (per-run rows, Gold-319)")
R["calibration"] = {}
for n, lab in MAIN.items():
    x = G.join(conds[n].set_index("filename")[["behavior_label", "confidence"]], how="inner"); x["ok"] = (x.behavior_label == x.gold).astype(float)
    x["b"] = pd.cut(x.confidence, np.linspace(0, 1, 11), include_lowest=True)
    g = x.groupby("b", observed=True).agg(acc=("ok", "mean"), conf=("confidence", "mean"), n=("ok", "size"))
    R["calibration"][lab] = {"mean_conf": round(float(x.confidence.mean()), 3), "acc": round(float(x.ok.mean()), 3),
                             "ece": round(float((g.n / len(x) * (g.acc - g.conf).abs()).sum()), 3), "auroc": round(float(roc_auc_score(x.ok, x.confidence)), 3)}
print(pd.DataFrame(R["calibration"]).T.to_string())

# ------------------------------------------------------------------ S. supplement (things we drop from the main text)
sec("S. SUPPLEMENT: prompt v1, ensembles, smoothing")
R["supp"] = {}
for base, v1, v2 in [("GPT-5.6", "gpt-5.6_5f_prompt_v1", "gpt-5.6_5f_prompt_v2"), ("Opus 5", "claude-opus-5_5f_prompt_v1", "claude-opus-5_5f_prompt_v2")]:
    j = J(v2).join(V[v1].rename("v1")); fn = lambda s: accuracy_score(s.gold, s.v1) - acc(s); b = cluster_boot(j, fn, B=B)
    R["supp"][f"prompt_v1_minus_v2_{base}"] = {"delta": round(fn(j), 3), "ci": ci(b)}
ens = pd.concat([V[n] for n in MAIN], axis=1).mode(axis=1)[0]; j = G.join(ens.rename("m")).dropna()
R["supp"]["ensemble_4_models_acc"] = round(acc(j), 3)
def smooth(pred, k=1):
    s = pred.sort_index(); vid = s.index.str.extract(r"_yt-?(.+?)_t\d{6}-")[0].values; idx, vals, out = s.index.tolist(), s.values, {}
    for i in range(len(idx)):
        win = [vals[q] for q in range(max(0, i - k), min(len(idx), i + k + 1)) if vid[q] == vid[i]]; mo = pd.Series(win).mode(); out[idx[i]] = vals[i] if len(mo) > 1 else mo[0]
    return pd.Series(out)
R["supp"]["smoothed_ref_acc"] = round(acc(G.join(smooth(V[REF]).rename("m")).dropna()), 3)
print(R["supp"])


# ================================================================== REV. re-analyses requested in review
sec("REV. RE-ANALYSES FROM REVIEW")
R["rev"] = {}
stand = re.compile(r"\b(?:stand|standing|stands|stood|upright)\b", re.I)
lying = re.compile(r"\b(?:lying|lies|lie|sitting|sits|seated|recumbent|prone|sprawl)\w*", re.I)
# R1. giraffe cell split; Resting labels whose note says standing (per-run rows on gold)
R["rev"]["giraffe_cell_split"] = {}; R["rev"]["standing_resting"] = {}
for n, lab in MAIN.items():
    j = J(n); gf = j[(j.sp == "giraffes") & (j.gold == "Feeding")]
    R["rev"]["giraffe_cell_split"][lab] = {"Uncertain": int((gf.m == "Uncertain").sum()), "Resting": int((gf.m == "Resting").sum()), "Locomotion": int((gf.m == "Locomotion").sum()), "n": len(gf)}
    x = G.join(conds[n].set_index("filename")[["behavior_label", "notes"]], how="inner")
    rr = x[x.behavior_label == "Resting"]; st = rr[rr.notes.str.contains(stand) & ~rr.notes.str.contains(lying)]
    R["rev"]["standing_resting"][lab] = {"resting_rows": len(rr), "note_says_standing": len(st), "share": round(len(st) / max(len(rr), 1), 3),
                                         "of_which_gold_feeding": int((st.gold == "Feeding").sum()), "by_species": st.sp.value_counts().to_dict()}
print("giraffe gold-Feeding, model label split:"); print(pd.DataFrame(R["rev"]["giraffe_cell_split"]).T.to_string())
print("\nResting labels whose note says standing (per-run rows, gold):"); print(pd.DataFrame(R["rev"]["standing_resting"]).T.to_string())
# R2. boundary cells across frame densities (GPT-5.6)
R["rev"]["cells_by_frames"] = {}
for n, k in FRAMES.items():
    j = J(n); ef = j[(j.sp == "elephants") & (j.gold == "Feeding")]; gf = j[(j.sp == "giraffes") & (j.gold == "Feeding")]
    R["rev"]["cells_by_frames"][k] = {"elephant_F_to_OI": int((ef.m == "ObjectInteraction").sum()), "giraffe_F_to_Unc": int((gf.m == "Uncertain").sum()), "giraffe_F_to_Rest": int((gf.m == "Resting").sum()), "giraffe_F_to_Loco": int((gf.m == "Locomotion").sum())}
print("\nGPT-5.6 boundary cells by frame count:"); print(pd.DataFrame(R["rev"]["cells_by_frames"]).T.to_string())
# R3. arm C vs species prior on macro-F1 and kappa, paired clustered; and arm C acc vs prior
R["rev"]["armC_vs_prior"] = {}
for n, lab in MAIN.items():
    r = rel["husbandry"]; m = conds[n].merge(r[["species", "note", "behavior_label"]].rename(columns={"note": "notes", "behavior_label": "relab"}), on=["species", "notes"])
    vn, _ = vote(m, "relab"); j = G.join(vn.rename("new")).dropna()
    out = {}
    for name, fn in [("acc", lambda s: accuracy_score(s.gold, s.new) - accuracy_score(s.gold, s.spb)),
                     ("macro_f1", lambda s: f1_score(s.gold, s.new, labels=LAB, average="macro", zero_division=0) - f1_score(s.gold, s.spb, labels=LAB, average="macro", zero_division=0)),
                     ("kappa", lambda s: cohen_kappa_score(s.gold, s.new) - cohen_kappa_score(s.gold, s.spb))]:
        b = cluster_boot(j, fn, B=B); out[name] = {"delta": round(fn(j), 3), "ci": ci(b)}
    out["macro_f1_C"] = round(f1_score(j.gold, j.new, labels=LAB, average="macro", zero_division=0), 3); out["kappa_C"] = round(cohen_kappa_score(j.gold, j.new), 3)
    R["rev"]["armC_vs_prior"][lab] = out
print("\narm C minus species prior (paired, clustered):"); print(pd.DataFrame(R["rev"]["armC_vs_prior"]).T.to_string())
# R4. human disagreements by species and video; feeder alternation table
dis = H[H.h1 != H.h2]
R["rev"]["human_disagree_by_species"] = dis.sp.value_counts().to_dict(); R["rev"]["human_disagree_by_video"] = dis.video.value_counts().to_dict()
print("\nhuman disagreements by species:", R["rev"]["human_disagree_by_species"], "by video:", R["rev"]["human_disagree_by_video"])
x = G.join(conds[REF][conds[REF].run == 1].set_index("filename")[["notes"]], how="inner")
seq = x[(x.video == "SzUfeMvI0Dw")].sort_index(); seq = seq[seq.gold.isin(["Feeding", "ObjectInteraction"])]
R["rev"]["feeder_alternation"] = [{"window": i[-22:-4], "gold": r.gold, "note": r.notes} for i, r in seq.iterrows() if "t0443" in i or "t0444" in i or "t0504" in i or "t0505" in i]
print("\nSzUfeMvI0Dw consecutive windows, gold vs GPT-5.6 run-1 note:"); [print(f"  {d['window']} {d['gold']:<18} {d['note']}") for d in R["rev"]["feeder_alternation"]]
# R5. per-species activity-budget TVD and review fraction
R["rev"]["budget_by_species"] = {}
for name, lbl in [("human2", Hs.h2)] + [(lab, V[n].reindex(Hs.index)) for n, lab in MAIN.items()]:
    R["rev"]["budget_by_species"][name] = {}
    for spc in ["elephants", "giraffes", "pandas"]:
        idx = Hs.index[Hs.sp == spc]; a = Hs.h1.reindex(idx).value_counts(normalize=True); b_ = lbl.reindex(idx).value_counts(normalize=True)
        a, b_ = a.align(b_, fill_value=0); R["rev"]["budget_by_species"][name][spc] = round(float(0.5 * (a - b_).abs().sum()), 3)
print("\nspecies-level budget TVD vs annotator 1:"); print(pd.DataFrame(R["rev"]["budget_by_species"]).T.to_string())
j = J(REF); R["rev"]["review_fraction_ref"] = {"boundary_windows_share_of_gold": round(float(((j.sp == "elephants") & (j.gold == "Feeding")).sum() + ((j.sp == "giraffes") & (j.gold == "Feeding")).sum()) / len(j), 3),
                                              "share_of_windows_model_says_OI_or_Unc_or_Rest_ele_gir": round(float((j.sp.isin(["elephants", "giraffes"]) & j.m.isin(["ObjectInteraction", "Uncertain"])).mean()), 3)}
# R6. cluster-level sign/permutation test on per-video paired differences (Tables 2 and 3)
from itertools import product
def perm_p(diffs, n=20000, seed=0):
    rng = np.random.default_rng(seed); d = np.asarray(diffs); obs = d.mean()
    flips = rng.choice([-1, 1], size=(n, len(d))); return float(((flips * d).mean(axis=1) >= obs).mean() if obs > 0 else ((flips * d).mean(axis=1) <= obs).mean())
R["rev"]["video_level_tests"] = {}
for n, lab in MAIN.items():
    j = J(n); pvd = j.groupby("video").apply(lambda g: acc(g) - accuracy_score(g.gold, g.spb), include_groups=False)
    R["rev"]["video_level_tests"][f"{lab}_minus_prior_acc"] = {"videos_positive": int((pvd > 0).sum()), "videos_negative": int((pvd < 0).sum()), "perm_p_two_sided": round(min(1.0, 2 * perm_p(pvd)), 4)}
    if n != REF:
        jj = j.join(ref); pvd = jj.groupby("video").apply(lambda g: acc(g) - accuracy_score(g.gold, g.ref), include_groups=False)
        R["rev"]["video_level_tests"][f"{lab}_minus_GPT_acc"] = {"videos_positive": int((pvd > 0).sum()), "videos_negative": int((pvd < 0).sum()), "perm_p_two_sided": round(min(1.0, 2 * perm_p(pvd)), 4)}
print("\nvideo-level permutation tests:"); print(pd.DataFrame(R["rev"]["video_level_tests"]).T.to_string())
# R7. clustering diagnostics for methods
def lag1(df, col):
    hit = tot = 0
    for _, g in df.sort_values("filename").groupby("video"):
        v = g[col].tolist(); hit += sum(a == b for a, b in zip(v, v[1:])); tot += len(v) - 1
    return hit / tot
R["rev"]["lag1_same_label_gold"] = round(lag1(gold, "gold"), 3)
json.dump(R, open(dpath("clean_analysis.json"), "w"), indent=1, default=str)
print("\nre-wrote data/clean_analysis.json with rev section")

# ================================================================== REV2. second batch of review re-analyses
sec("REV2. STATISTICS, THIRD CELL, NOTE CONTENT, BUDGET ESTIMATOR")
from scipy import stats as sps
def per_video(j, fn): return j.groupby("video").apply(fn, include_groups=False)
def cluster_t(d):
    d = np.asarray(d, float); m = d.mean(); se = d.std(ddof=1) / np.sqrt(len(d)); t = sps.t.ppf(0.975, len(d) - 1)
    return [round(m - t * se, 3), round(m + t * se, 3)], round(float(2 * sps.t.sf(abs(m / se), len(d) - 1)), 4)
def signflip_p(d, n=20000, seed=0):
    rng = np.random.default_rng(seed); d = np.asarray(d, float); obs = abs(d.mean()); fl = rng.choice([-1, 1], size=(n, len(d)))
    return round(float((abs((fl * d).mean(axis=1)) >= obs).mean()), 4)
def bca(j, fn, B=B, seed=0):
    boots = cluster_boot(j, fn, B=B, seed=seed); theta = fn(j); vids = j.video.unique()
    z0 = sps.norm.ppf(max(min((boots < theta).mean(), 1 - 1e-6), 1e-6))
    jk = np.array([fn(j[j.video != v]) for v in vids]); jm = jk.mean()
    a = ((jm - jk) ** 3).sum() / (6 * (((jm - jk) ** 2).sum()) ** 1.5 + 1e-12)
    def q(alpha):
        z = sps.norm.ppf(alpha); adj = sps.norm.cdf(z0 + (z0 + z) / (1 - a * (z0 + z))); return float(np.percentile(boots, 100 * adj))
    return [round(q(0.025), 3), round(q(0.975), 3)]
R["rev2"] = {}
rows = []
for n, lab in MAIN.items():
    j = J(n)
    for name, fn in [("minus_prior_acc", lambda s: acc(s) - accuracy_score(s.gold, s.spb)),
                     ("minus_prior_mf1", lambda s: mf1(s) - f1_score(s.gold, s.spb, labels=LAB, average="macro", zero_division=0)),
                     ("minus_prior_kappa", lambda s: kap(s) - cohen_kappa_score(s.gold, s.spb))]:
        pv_ = per_video(j, fn); ct, ctp = cluster_t(pv_); b = cluster_boot(j, fn, B=B)
        rows.append({"model": lab, "contrast": name, "delta": round(fn(j), 3), "pct_ci": ci(b), "bca_ci": bca(j, fn), "cluster_t_ci": ct, "cluster_t_p": ctp, "signflip_p": signflip_p(pv_), "boot_p": round(pval(b), 4)})
    if n != REF:
        jj = j.join(ref); fn = lambda s: acc(s) - accuracy_score(s.gold, s.ref); pv_ = per_video(jj, fn)
        ct, ctp = cluster_t(pv_); b = cluster_boot(jj, fn, B=B)
        rows.append({"model": lab, "contrast": "minus_GPT_acc", "delta": round(fn(jj), 3), "pct_ci": ci(b), "bca_ci": bca(jj, fn), "cluster_t_ci": ct, "cluster_t_p": ctp, "signflip_p": signflip_p(pv_), "boot_p": round(pval(b), 4)})
acc_prior = [r for r in rows if r["contrast"] in ("minus_prior_acc", "minus_prior_mf1")]
srt = sorted(acc_prior, key=lambda r: r["boot_p"])
_run = 0.0
for i, r in enumerate(srt):
    _run = max(_run, min(1.0, (8 - i) * r["boot_p"])); r["holm_p_over_8"] = round(_run, 4)   # step-down, monotone
R["rev2"]["robust_contrasts"] = rows; print(pd.DataFrame(rows).to_string(index=False))
LAB3 = ["Feeding", "Locomotion", "Resting"]; R["rev2"]["mf1_3class"] = {}
for n, lab in MAIN.items():
    j = J(n); fn = lambda s: f1_score(s.gold, s.m, labels=LAB3, average="macro", zero_division=0) - f1_score(s.gold, s.spb, labels=LAB3, average="macro", zero_division=0)
    b = cluster_boot(j, fn, B=B); pv3 = per_video(j, fn); ct3, _ = cluster_t(pv3)
    R["rev2"]["mf1_3class"][lab] = {"model": round(f1_score(j.gold, j.m, labels=LAB3, average="macro", zero_division=0), 3), "prior": round(f1_score(j.gold, j.spb, labels=LAB3, average="macro", zero_division=0), 3), "delta": round(fn(j), 3), "ci": ci(b), "bca": bca(j, fn), "cluster_t_ci": ct3, "signflip_p": signflip_p(pv3), "videos_positive": int((pv3 > 0).sum())}
print("\n3-class macro-F1 vs prior:"); print(pd.DataFrame(R["rev2"]["mf1_3class"]).T.to_string())
def deff(pred):
    g = G.assign(ok=(pred.reindex(G.index).values == G.gold.values).astype(float)); m = g.groupby("video").ok.agg(["mean", "count"]); k, N = len(m), len(g); p = g.ok.mean()
    msb = (m["count"] * (m["mean"] - p) ** 2).sum() / (k - 1); msw = sum(((g[g.video == v].ok - m.loc[v, "mean"]) ** 2).sum() for v in m.index) / (N - k)
    m0 = (N - (m["count"] ** 2).sum() / N) / (k - 1); icc = max(0.0, (msb - msw) / (msb + (m0 - 1) * msw)); return round(float(icc), 3), round(float(1 + (N / k - 1) * icc), 2), round(float(N / (1 + (N / k - 1) * icc)), 1)
R["rev2"]["design_effect"] = {lab: dict(zip(["icc", "deff", "n_eff"], deff(V[n]))) for n, lab in MAIN.items()}
print("\ndesign effect:", R["rev2"]["design_effect"])
kw = {"Resting": r"\b(?:lying|lies|sitting|sits|seated|rest|recumbent)\w*", "Locomotion": r"\b(?:walk|climb|swim|moves|moving|pacing|strides)\w*", "Feeding": r"\b(?:eat|feed|chew|bamboo|hay|browse|graz|food|forag|mouth)\w*",
      "ObjectInteraction": r"\b(?:ball|barrel|box|fixture|object|log|toy|enrichment|rope|tire)\w*", "Social": r"\b(?:another|other|juvenile|calf|conspecific|contact|interact)\w*", "OutOfFrame": r"\b(?:not visible|absent|out of|leaves frame|exits)\b", "Uncertain": r"\b(?:no (?:single|clear|defined)|uncertain|unclear|ambiguous|mixed)\b"}
allm = pd.concat([conds[n].assign(c=lab) for n, lab in MAIN.items()])
ra = allm.merge(rel["blind"][["species", "note", "behavior_label"]].rename(columns={"note": "notes", "behavior_label": "relab"}), on=["species", "notes"])
ra["has_kw"] = [bool(re.search(kw[l], t, re.I)) for l, t in zip(ra.behavior_label, ra.notes)]; ra["ok"] = ra.relab == ra.behavior_label
ra["video"] = ra.filename.str.extract(r"_yt-?(.+?)_t\d{6}-")[0]
R["rev2"]["sufficiency_detail"] = {"by_label": ra.groupby("behavior_label").ok.mean().round(3).to_dict(), "n_by_label": ra.behavior_label.value_counts().to_dict(),
                                   "with_keyword": round(float(ra[ra.has_kw].ok.mean()), 3), "without_keyword": round(float(ra[~ra.has_kw].ok.mean()), 3), "share_with_keyword": round(float(ra.has_kw.mean()), 3),
                                   "uncertain_reproduced_4cond": round(float(ra[ra.behavior_label == "Uncertain"].ok.mean()), 3), "notes_naming_species": round(float(ra.notes.str.contains(r"elephant|giraffe|panda", case=False).mean()), 3),
                                   "ci_pooled": ci(cluster_boot(ra, lambda s: (s.relab == s.behavior_label).mean(), B=1000))}
for n, lab in MAIN.items():
    rc = conds[n].merge(rel["husbandry"][["species", "note", "behavior_label"]].rename(columns={"note": "notes", "behavior_label": "relab"}), on=["species", "notes"])
    R["relabel"][lab]["husbandry"]["writer_reader_agreement"] = round(float((rc.relab == rc.behavior_label).mean()), 3)
print("\nsufficiency detail:", R["rev2"]["sufficiency_detail"])
food = re.compile(r"\b(?:hay|food|feed|feeder|feeding|eat|eating|chew|browse|leaves|foliage|bamboo|vegetation|forag|graz|mouth)\w*", re.I)
deny = re.compile(r"\b(?:no|not|without|neither)\b[^.;]{0,25}\b(?:feed|eat|food|forag|chew)\w*", re.I)
def content(sub):
    d_ = sub.notes.str.contains(deny); f_ = sub.notes.str.contains(food) & ~d_
    return {"n_rows": len(sub), "names_food_or_feeder": int(f_.sum()), "denies_feeding": int(d_.sum()), "silent": int((~f_ & ~d_).sum())}
R["rev2"]["note_content"] = {}
for n, lab in MAIN.items():
    x = G.join(conds[n].set_index("filename")[["behavior_label", "notes"]], how="inner")
    R["rev2"]["note_content"][lab] = {
        "elephant_cell": content(x[(x.sp == "elephants") & (x.gold == "Feeding") & (x.behavior_label == "ObjectInteraction")]),
        "giraffe_cell": content(x[(x.sp == "giraffes") & (x.gold == "Feeding") & x.behavior_label.isin(["Uncertain", "Resting"])]),
        "panda_gold_resting": content(x[(x.sp == "pandas") & (x.gold == "Resting")]),
        "panda_gold_resting_model_feeding_rows": int(((x.sp == "pandas") & (x.gold == "Resting") & (x.behavior_label == "Feeding")).sum()),
        "panda_gold_resting_rows": int(((x.sp == "pandas") & (x.gold == "Resting")).sum())}
print("\nnote content by cell:"); print(pd.DataFrame({(m, c): v for m, d in R["rev2"]["note_content"].items() for c, v in d.items() if isinstance(v, dict)}).T.to_string())
R["rev2"]["panda_cell"] = {}
for n, lab in MAIN.items():
    j = J(n); pr = j[(j.sp == "pandas") & (j.gold == "Resting")]
    R["rev2"]["panda_cell"][lab] = {"gold_resting_n": len(pr), "labelled_feeding": int((pr.m == "Feeding").sum()), "labelled_locomotion": int((pr.m == "Locomotion").sum())}
pn = pd.concat([conds[n].set_index("filename")[["notes"]].assign(c=lab) for n, lab in MAIN.items()])
pr_idx = G.index[(G.sp == "pandas") & (G.gold == "Resting")]
flag = pn.loc[pn.index.isin(pr_idx)].groupby(level=0).notes.apply(lambda s: bool(s.str.contains(r"\b(?:bamboo|eat|eating|chew|food|mouth|feed)\w*", case=False).any()))
R["rev2"]["panda_cell"]["gold_resting_windows_with_any_food_note"] = int(flag.sum()); R["rev2"]["panda_cell"]["gold_resting_windows"] = int(len(pr_idx))
print("\npanda cell:", R["rev2"]["panda_cell"])
R["rev2"]["abstention"] = {}
for n, lab in MAIN.items():
    j = J(n); cov = j[~j.m.isin(EX)]; R["rev2"]["abstention"][lab] = {"coverage": round(float(len(cov) / len(j)), 3), "acc_on_covered": round(float(acc(cov)), 3), "uncertain_or_oof_errors": int(j.m.isin(EX).sum())}
print("\nabstention:", R["rev2"]["abstention"])
R["rev2"]["merge_sensitivity"] = {}
gm = G.assign(g2=G.gold.replace({"ObjectInteraction": "Feeding"})); lo2 = {}
for v in gm.video.unique():
    mm_ = gm[gm.video != v].groupby("sp").g2.agg(lambda s: s.mode()[0]).to_dict()
    for fn_, r in gm[gm.video == v].iterrows(): lo2[fn_] = mm_[r.sp]
gm["spb2"] = pd.Series(lo2); LAB2 = ["Feeding", "Locomotion", "Resting", "Social"]
R["rev2"]["merge_sensitivity"]["prior_acc"] = round(accuracy_score(gm.g2, gm.spb2), 3); R["rev2"]["merge_sensitivity"]["prior_mf1"] = round(f1_score(gm.g2, gm.spb2, labels=LAB2, average="macro", zero_division=0), 3)
for n, lab in MAIN.items():
    p = V[n].reindex(gm.index).replace({"ObjectInteraction": "Feeding"}); j = gm.join(p.rename("m2")).dropna()
    fn = lambda s: accuracy_score(s.g2, s.m2) - accuracy_score(s.g2, s.spb2); b = cluster_boot(j, fn, B=B)
    R["rev2"]["merge_sensitivity"][lab] = {"acc": round(accuracy_score(j.g2, j.m2), 3), "mf1": round(f1_score(j.g2, j.m2, labels=LAB2, average="macro", zero_division=0), 3), "acc_minus_prior": round(fn(j), 3), "ci": ci(b)}
print("\nmerge sensitivity:", R["rev2"]["merge_sensitivity"])
VID = H.set_index("filename").video
def tvd_vec(ref_lbl, lbl, labels=None):
    out = {}
    for v, idx in Hs.groupby(VID).groups.items():
        a = ref_lbl.reindex(idx); b_ = lbl.reindex(idx)
        if labels is not None: a = a[a.isin(labels)]; b_ = b_[b_.isin(labels)]
        pa = a.value_counts(normalize=True); pb = b_.value_counts(normalize=True); pa, pb = pa.align(pb, fill_value=0); out[v] = float(0.5 * (pa - pb).abs().sum())
    return pd.Series(out)
def boot_mean(vec, B=B, seed=0):
    rng = np.random.default_rng(seed); v = vec.values; return ci(np.array([v[rng.integers(0, len(v), len(v))].mean() for _ in range(B)]))
R["rev2"]["budget"] = {}; h2v = tvd_vec(Hs.h1, Hs.h2)
for name, lbl in [("human2", Hs.h2)] + [(lab, V[n].reindex(Hs.index)) for n, lab in MAIN.items()]:
    v7 = tvd_vec(Hs.h1, lbl); v5 = tvd_vec(Hs.h1, lbl, LAB); vs = tvd_vec(Hs.h2, lbl); vm = tvd_vec(Hs.h1.replace({"ObjectInteraction": "Feeding"}), lbl.replace({"ObjectInteraction": "Feeding"}))
    d = {"mean_tvd": round(float(v7.mean()), 3), "ci_boot": boot_mean(v7), "ci_t": cluster_t(v7)[0], "substantive_only_mean": round(float(v5.mean()), 3), "substantive_only_ci_t": cluster_t(v5)[0],
         "vs_annotator2_mean": round(float(vs.mean()), 3), "merged_FOI_mean": round(float(vm.mean()), 3)}
    if name != "human2":
        pdiff = v7 - h2v; d["paired_minus_human2"] = round(float(pdiff.mean()), 3); d["paired_ci_t"] = cluster_t(pdiff)[0]; d["videos_model_closer_than_human2"] = int((pdiff < 0).sum())
    R["rev2"]["budget"][name] = d
print("\nbudget (corrected):"); print(pd.DataFrame(R["rev2"]["budget"]).T.to_string())
j = J(REF); ef = j[(j.sp == "elephants") & (j.gold == "Feeding") & (j.m == "ObjectInteraction")]
R["rev2"]["elephant_cell_by_video_ref"] = ef.video.value_counts().to_dict(); R["rev2"]["gold_OI_by_video"] = G[G.gold == "ObjectInteraction"].video.value_counts().to_dict()
R["rev2"]["per_run"] = {}
for n, lab in MAIN.items():
    out = []
    for r_, g in conds[n].groupby("run"):
        jj = G.join(g.set_index("filename").behavior_label.rename("m")).dropna(); out.append(round(acc(jj) - accuracy_score(jj.gold, jj.spb), 3))
    R["rev2"]["per_run"][lab] = out
R["rev2"]["three_way_ties"] = {lab: int((conds[n].pivot_table(index="filename", columns="run", values="behavior_label", aggfunc="first").nunique(axis=1) == 3).sum()) for n, lab in MAIN.items()}
print("\nper-run acc minus prior:", R["rev2"]["per_run"], "ties:", R["rev2"]["three_way_ties"])
json.dump(R, open(dpath("clean_analysis.json"), "w"), indent=1, default=str)
print("\nre-wrote data/clean_analysis.json with rev2 section")

# ================================================================== REV3. external-review re-analyses
sec("REV3. CAMERA CLUSTERING, ESTIMANDS, ALL-348, EXCLUSIONS, CONFIDENCE COVERAGE, ROUTING")
import csv as _csv
prov = {r["video_id"]: r for r in _csv.DictReader(open(dpath("video_provenance.csv")))}
def camera_of(v):
    ch = prov[v]["uploader_channel"]; spc = prov[v]["species"]
    if ch.startswith("San Diego"): return "SDZSP-elephant-cam"
    if ch.startswith("Ozolio"): return f"Houston-{spc}-cam"
    if ch.startswith("Explore"): return "Wolong-panda-cam"
    if ch.startswith("unknown"): return f"unknown-{v}"
    return f"thirdparty-{v}"
CAM = {v: camera_of(v) for v in prov}
R["rev3"] = {"camera_clusters": sorted(set(CAM.values())), "n_cameras": len(set(CAM.values())), "camera_of_video": CAM}
print("camera clusters:", R["rev3"]["n_cameras"], sorted(set(CAM.values())))
def by_cam(j): return j.assign(video=j.video.map(CAM))
def bca_cam(j, fn): return bca(by_cam(j), fn)
# C1. headline intervals re-clustered by camera
R["rev3"]["camera"] = {"human_kappa_ci": ci(cluster_boot(by_cam(H), lambda s: cohen_kappa_score(s.h1, s.h2), B=B)), "main": {}, "vs_prior": {}, "vs_ref": {}, "mf1_3class": {}, "frames": {}, "relabel_C": {}, "budget": {}}
for n, lab in MAIN.items():
    j = J(n); jc = by_cam(j)
    R["rev3"]["camera"]["main"][lab] = {"acc_ci": ci(cluster_boot(jc, acc, B=B)), "mf1_ci": ci(cluster_boot(jc, mf1, B=B))}
    out = {}
    for name, fn in [("acc", lambda s: acc(s) - accuracy_score(s.gold, s.spb)), ("macro_f1", lambda s: mf1(s) - f1_score(s.gold, s.spb, labels=LAB, average="macro", zero_division=0)), ("kappa", lambda s: kap(s) - cohen_kappa_score(s.gold, s.spb))]:
        b = cluster_boot(jc, fn, B=B); out[name] = {"delta": round(fn(j), 3), "pct_ci": ci(b), "bca_ci": bca(jc, fn), "boot_p": round(pval(b), 4)}
    R["rev3"]["camera"]["vs_prior"][lab] = out
    fn3 = lambda s: f1_score(s.gold, s.m, labels=LAB3, average="macro", zero_division=0) - f1_score(s.gold, s.spb, labels=LAB3, average="macro", zero_division=0)
    b = cluster_boot(jc, fn3, B=B); R["rev3"]["camera"]["mf1_3class"][lab] = {"delta": round(fn3(j), 3), "pct_ci": ci(b), "bca_ci": bca(jc, fn3)}
    if n != REF:
        jj = by_cam(j.join(ref)); fn = lambda s: acc(s) - accuracy_score(s.gold, s.ref); b = cluster_boot(jj, fn, B=B)
        R["rev3"]["camera"]["vs_ref"][lab] = {"delta": round(fn(jj), 3), "pct_ci": ci(b), "bca_ci": bca(jj, fn), "boot_p": round(pval(b), 4)}
    rc = conds[n].merge(rel["husbandry"][["species", "note", "behavior_label"]].rename(columns={"note": "notes", "behavior_label": "relab"}), on=["species", "notes"])
    vn, _ = vote(rc, "relab"); jr = by_cam(G.join(V[n].rename("m")).join(vn.rename("new")).dropna()); fn = lambda s: accuracy_score(s.gold, s.new) - accuracy_score(s.gold, s.m)
    R["rev3"]["camera"]["relabel_C"][lab] = {"delta": round(fn(jr), 3), "pct_ci": ci(cluster_boot(jr, fn, B=B))}
for n, k in FRAMES.items():
    if n == REF: continue
    jj = by_cam(J(n).join(ref)); fn = lambda s: acc(s) - accuracy_score(s.gold, s.ref); R["rev3"]["camera"]["frames"][k] = {"delta": round(fn(jj), 3), "pct_ci": ci(cluster_boot(jj, fn, B=B))}
# budget by camera: per-camera TVD (pool windows per camera), t-interval, paired vs annotator 2
CAMV = H.set_index("filename").video.map(CAM)
def tvd_vec_cam(ref_lbl, lbl):
    out = {}
    for c, idx in Hs.groupby(CAMV).groups.items():
        pa = ref_lbl.reindex(idx).value_counts(normalize=True); pb = lbl.reindex(idx).value_counts(normalize=True); pa, pb = pa.align(pb, fill_value=0); out[c] = float(0.5 * (pa - pb).abs().sum())
    return pd.Series(out)
h2c = tvd_vec_cam(Hs.h1, Hs.h2)
for name, lbl in [("human2", Hs.h2)] + [(lab, V[n].reindex(Hs.index)) for n, lab in MAIN.items()]:
    vc = tvd_vec_cam(Hs.h1, lbl); d = {"mean_tvd": round(float(vc.mean()), 3), "ci_t": cluster_t(vc)[0]}
    if name != "human2": pdiff = vc - h2c; d["paired_minus_human2"] = round(float(pdiff.mean()), 3); d["paired_ci_t"] = cluster_t(pdiff)[0]; d["cameras_model_closer"] = int((pdiff < 0).sum())
    R["rev3"]["camera"]["budget"][name] = d
print("camera-clustered vs prior:"); print(pd.DataFrame({m: {k: f"{v['delta']:+.3f} {v['pct_ci']} bca {v['bca_ci']}" for k, v in d.items()} for m, d in R["rev3"]["camera"]["vs_prior"].items()}).T.to_string())
print("camera-clustered 3-class mf1:", R["rev3"]["camera"]["mf1_3class"]); print("camera-clustered vs GPT:", R["rev3"]["camera"]["vs_ref"]); print("camera budget:", R["rev3"]["camera"]["budget"])
# C2. estimand separation: per-video means alongside pooled deltas
for r in R["rev2"]["robust_contrasts"]:
    lab = r["model"]; n = [k for k, v in MAIN.items() if v == lab][0]; j = J(n)
    if r["contrast"] == "minus_prior_acc": fn = lambda s: acc(s) - accuracy_score(s.gold, s.spb)
    elif r["contrast"] == "minus_prior_mf1": fn = lambda s: mf1(s) - f1_score(s.gold, s.spb, labels=LAB, average="macro", zero_division=0)
    elif r["contrast"] == "minus_GPT_acc": j = j.join(ref); fn = lambda s: acc(s) - accuracy_score(s.gold, s.ref)
    else: fn = None
    r["per_video_mean"] = round(float(per_video(j, fn).mean()), 3) if fn else None
for n, lab in MAIN.items():
    j = J(n); fn3 = lambda s: f1_score(s.gold, s.m, labels=LAB3, average="macro", zero_division=0) - f1_score(s.gold, s.spb, labels=LAB3, average="macro", zero_division=0)
    R["rev2"]["mf1_3class"][lab]["per_video_mean"] = round(float(per_video(j, fn3).mean()), 3)
    R["rev2"]["mf1_3class"][lab]["videos_missing_a_class"] = int(sum(1 for v, g in j.groupby("video") if g.gold.nunique() < 3))
# C3. all 348 windows against each annotator separately (7 labels) and consensus-333
R["rev3"]["all348"] = {}
cons = H[H.h1 == H.h2].set_index("filename")
for n, lab in MAIN.items():
    m = V[n].reindex(Hs.index); c = V[n].reindex(cons.index)
    R["rev3"]["all348"][lab] = {"acc_vs_h1": round(float((m == Hs.h1).mean()), 3), "acc_vs_h2": round(float((m == Hs.h2).mean()), 3), "kappa_vs_h1": round(cohen_kappa_score(Hs.h1, m), 3), "kappa_vs_h2": round(cohen_kappa_score(Hs.h2, m), 3),
                                "acc_consensus333": round(float((c == cons.h1).mean()), 3), "kappa_consensus333": round(cohen_kappa_score(cons.h1, c), 3)}
print("all-348:", R["rev3"]["all348"])
# C4. exclusion sensitivity: drop the three unavailable videos; drop the two compilations
UNAVAIL = [v for v in prov if prov[v]["available_2026_09_10"] == "no"]; COMPS = [v for v in prov if "compilation" in prov[v]["camera_type"]]
R["rev3"]["exclusions"] = {"unavailable": UNAVAIL, "compilations": COMPS}
for tag, drop in [("without_unavailable", UNAVAIL), ("without_compilations", COMPS), ("without_both", UNAVAIL + COMPS)]:
    R["rev3"]["exclusions"][tag] = {}
    for n, lab in MAIN.items():
        j = J(n); j = j[~j.video.isin(drop)]; fn = lambda s: acc(s) - accuracy_score(s.gold, s.spb); b = cluster_boot(j, fn, B=B)
        fnm = lambda s: mf1(s) - f1_score(s.gold, s.spb, labels=LAB, average="macro", zero_division=0); bm = cluster_boot(j, fnm, B=B)
        R["rev3"]["exclusions"][tag][lab] = {"n": len(j), "acc": round(acc(j), 3), "acc_minus_prior": round(fn(j), 3), "ci": ci(b), "mf1_minus_prior": round(fnm(j), 3), "mf1_ci": ci(bm)}
print("exclusions:", json.dumps(R["rev3"]["exclusions"], indent=0)[:1500])
# C5. confidence coverage curve (mean confidence over runs; majority label), video-bootstrap CI on accuracy of accepted windows
R["rev3"]["confidence_coverage"] = {}
for n, lab in MAIN.items():
    conf = conds[n].groupby("filename").confidence.mean(); j = J(n).assign(conf=lambda d: d.index.map(conf)); rows_ = []
    for t in [0.0, 0.7, 0.8, 0.9, 0.95]:
        k = j[j.conf >= t]
        if len(k) < 10: rows_.append({"tau": t, "coverage": round(len(k) / len(j), 3), "acc": None, "ci": None}); continue
        b = cluster_boot(k, acc, B=1000); rows_.append({"tau": t, "coverage": round(len(k) / len(j), 3), "acc": round(acc(k), 3), "ci": ci(b)})
    R["rev3"]["confidence_coverage"][lab] = rows_
print("confidence coverage:", R["rev3"]["confidence_coverage"]["GPT-5.6"])
# C6. keeper-routing rule: route if majority label is Uncertain/OutOfFrame, or any run's note names an enclosure object, or reports no defined behaviour
objw = re.compile(r"\b(?:ball|barrel|box|fixture|object|log|toy|enrichment|rope|tire|feeder|net|rack|structure|railing|barrier|fence|wall)\w*", re.I)
nodef = re.compile(r"no (?:single|clear|defined)|does not match|no defined|uncertain|unclear", re.I)
R["rev3"]["routing"] = {"rule": "route if majority label is Uncertain or OutOfFrame, or any of the three notes names an enclosure object (ball, barrel, box, fixture, object, log, toy, enrichment, rope, tire, feeder, net, rack, structure, railing, barrier, fence, wall), or any note reports no defined behaviour"}
for n, lab in MAIN.items():
    j = J(n); notes = conds[n].groupby("filename").notes.apply(lambda s: " || ".join(s))
    flag = j.index.map(lambda f: bool(objw.search(notes.get(f, ""))) or bool(nodef.search(notes.get(f, "")))) | j.m.isin(EX).values
    j = j.assign(routed=flag, err=(j.m != j.gold))
    R["rev3"]["routing"][lab] = {"routed_share": round(float(j.routed.mean()), 3), "errors_total": int(j.err.sum()), "errors_caught": int((j.routed & j.err).sum()), "errors_remaining": int((~j.routed & j.err).sum()),
                                 "acc_unrouted": round(float(1 - j[~j.routed].err.mean()), 3), "routed_by_species": j.groupby("sp").routed.mean().round(3).to_dict()}
print("routing:", R["rev3"]["routing"])
# C7. note-coding rules, documented for the paper
R["rev3"]["note_coding_rules"] = {"food_or_feeder": food.pattern, "denies_feeding": deny.pattern, "standing": stand.pattern, "lying_or_sitting_excluded": lying.pattern, "feeder_like_object": feeder.pattern, "routing_object": objw.pattern, "routing_no_defined": nodef.pattern}
json.dump(R, open(dpath("clean_analysis.json"), "w"), indent=1, default=str)
print("\nre-wrote data/clean_analysis.json with rev3 section")
