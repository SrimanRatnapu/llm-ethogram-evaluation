#!/usr/bin/env python3
"""Extended evaluation of the notes-only relabel arms (data/relabel_from_notes/*.csv).

  python3 analysis/eval_relabel.py            # requires >= 90% coverage per condition
  python3 analysis/eval_relabel.py --partial  # score whatever rows exist (progress check)
"""
import argparse, glob, os, re, sys
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.metrics import accuracy_score, f1_score, cohen_kappa_score

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from analyze_benchmark import load, gold_set, cluster_boot, LAB, EX   # noqa: E402

pd.set_option("display.width", 250)
LABELS = LAB + ["OutOfFrame", "Uncertain"]
ARMS = ["blind", "species", "husbandry", "husbandry_feeder", "husbandry_posture"]


def ci(b): return (float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5)))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--partial", action="store_true"); args = ap.parse_args()
    gold, H = gold_set(); G = gold.set_index("filename"); G["sp"] = G.index.str.split("_").str[0]
    rel = pd.concat([pd.read_csv(f) for f in sorted((ROOT / "data" / "relabel_from_notes").glob("*.csv"))])
    rel = rel[rel.behavior_label.isin(LABELS)]
    readers = sorted(rel.model.unique())
    print(f"relabel rows: {len(rel)}; per arm: {rel.arm.value_counts().to_dict()}; readers: {readers}\n")

    conds = {os.path.basename(f)[:-4]: load(f) for f in sorted(glob.glob(str(ROOT / "data/labels_multimodel/*.csv")))}
    for d in conds.values(): d["notes"] = d.notes.fillna("").astype(str).str.strip()

    rows, per_sp, votes = [], [], {}
    for cond, d in conds.items():
        for arm in ARMS:
            r = rel[rel.arm == arm][["species", "note", "behavior_label", "confidence"]].rename(
                columns={"note": "notes", "behavior_label": "relab", "confidence": "relab_conf"})
            m = d.merge(r, on=["species", "notes"], how="inner")
            cov = len(m) / len(d)
            if cov < 0.9 and not args.partial: continue
            if len(m) < 100: continue
            suff = (m.relab == m.behavior_label).mean()
            def vote(col):
                piv = m.pivot_table(index="filename", columns="run", values=col, aggfunc="first")
                return piv.mode(axis=1)[0]
            j = G.join(vote("behavior_label").rename("orig")).join(vote("relab").rename("new")).dropna()
            votes[(cond, arm)] = j
            st = lambda s: accuracy_score(s.gold, s.new) - accuracy_score(s.gold, s.orig)
            b = cluster_boot(j, st, B=2000); lo, hi = ci(b)
            rows.append({"condition": cond, "arm": arm, "coverage": round(cov, 2), "n_gold": len(j),
                         "sufficiency": round(suff, 3),
                         "acc_orig": round(accuracy_score(j.gold, j.orig), 3), "acc_new": round(accuracy_score(j.gold, j.new), 3),
                         "d_acc": round(st(j), 3), "ci_lo": round(lo, 3), "ci_hi": round(hi, 3),
                         "mF1_orig": round(f1_score(j.gold, j.orig, labels=LAB, average="macro", zero_division=0), 3),
                         "mF1_new": round(f1_score(j.gold, j.new, labels=LAB, average="macro", zero_division=0), 3),
                         "F2OI_orig": int(((j.gold == "Feeding") & (j.orig == "ObjectInteraction")).sum()),
                         "F2OI_new": int(((j.gold == "Feeding") & (j.new == "ObjectInteraction")).sum()),
                         "OIrec_orig": round((j[j.gold == "ObjectInteraction"].orig == "ObjectInteraction").mean(), 2),
                         "OIrec_new": round((j[j.gold == "ObjectInteraction"].new == "ObjectInteraction").mean(), 2),
                         "Frec_orig": round((j[j.gold == "Feeding"].orig == "Feeding").mean(), 2),
                         "Frec_new": round((j[j.gold == "Feeding"].new == "Feeding").mean(), 2),
                         "unc_orig": round(j.orig.eq("Uncertain").mean(), 3), "unc_new": round(j.new.eq("Uncertain").mean(), 3)})
            for sp, g in j.groupby("sp"):
                per_sp.append({"condition": cond, "arm": arm, "species": sp, "n": len(g),
                               "acc_orig": round((g.orig == g.gold).mean(), 3), "acc_new": round((g.new == g.gold).mean(), 3)})
    R = pd.DataFrame(rows)
    print("=== MAIN: sufficiency and gold accuracy after substituting the reader label (majority of 3 runs) ===")
    print(R.to_string(index=False))
    print("\n=== PER-SPECIES accuracy, original -> reader label ===")
    P = pd.DataFrame(per_sp)
    if len(P):
        print(P.pivot_table(index=["condition", "arm"], columns="species", values=["acc_orig", "acc_new"]).round(3).to_string())

    # sufficiency by original label: which labels does the reader NOT reproduce?
    print("\n=== SUFFICIENCY by original label (all conditions pooled, per-run rows) ===")
    allr = pd.concat([d.assign(cond=n) for n, d in conds.items()])
    for arm in ARMS:
        r = rel[rel.arm == arm][["species", "note", "behavior_label"]].rename(columns={"note": "notes", "behavior_label": "relab"})
        m = allr.merge(r, on=["species", "notes"], how="inner")
        if len(m) < 100: continue
        m = m.assign(ok=(m.relab == m.behavior_label))
        t = m.groupby("behavior_label").ok.agg(n="size", reproduced="mean").round(3)
        print(f"\n[{arm}] n={len(m)}"); print(t.T.to_string())
        ct = pd.crosstab(m.behavior_label, m.relab)
        off = ct.copy(); np.fill_diagonal(off.values, 0) if off.shape[0] == off.shape[1] else None
        print("  largest original->reader moves:", (off.stack().sort_values(ascending=False).head(5)).to_dict() if off.size else {})

    # reader behaviour on feeder-object notes, by arm
    print("\n=== READER label on notes naming ball/barrel/box/fixture + manipulation, elephants, gold Feeding vs gold ObjectInteraction (reference condition, per-run rows) ===")
    feeder = re.compile(r"\b(?:ball|barrel|box|fixture|hanging|feeder|net|rack)\b", re.I)
    # reference = best-covered condition (falls back to Opus 5 v2 when GPT notes are not relabelled)
    ref_name = "gpt-5.6_5f_prompt_v2" if ("gpt-5.6_5f_prompt_v2" in set(R.condition)) else "claude-opus-5_5f_prompt_v2"
    print(f"\n(reference condition for the sections below: {ref_name})")
    ref = conds[ref_name]
    jj = G.join(ref.set_index("filename")[["species", "notes", "behavior_label"]], how="inner")
    jj = jj[(jj.sp == "elephants") & jj.notes.str.contains(feeder)]
    for arm in ARMS:
        r = rel[rel.arm == arm][["species", "note", "behavior_label"]].rename(columns={"note": "notes", "behavior_label": "relab"})
        m = jj.reset_index().merge(r, on=["species", "notes"], how="inner")
        if len(m) < 20: continue
        print(f"\n[{arm}] n rows={len(m)}")
        print(pd.crosstab(m.gold, m.relab).to_string())

    # giraffe: what does the reader do with 'standing stationary' notes that the writer called Uncertain?
    print("\n=== GIRAFFE gold-Feeding rows the writer called Uncertain: reader label by arm (reference condition) ===")
    gi = G.join(ref.set_index("filename")[["species", "notes", "behavior_label"]], how="inner")
    gi = gi[(gi.sp == "giraffes") & (gi.gold == "Feeding") & (gi.behavior_label == "Uncertain")]
    for arm in ARMS:
        r = rel[rel.arm == arm][["species", "note", "behavior_label"]].rename(columns={"note": "notes", "behavior_label": "relab"})
        m = gi.reset_index().merge(r, on=["species", "notes"], how="inner")
        if len(m): print(f"  [{arm}] n={len(m)}", m.relab.value_counts().to_dict())

    # inter-arm agreement and reader-vs-human kappa on all 348 windows (ref condition)
    print("\n=== KAPPA vs humans on all 348 windows, reference condition: original writer label vs reader label per arm ===")
    Hs = H.set_index("filename")
    for arm in ARMS:
        r = rel[rel.arm == arm][["species", "note", "behavior_label"]].rename(columns={"note": "notes", "behavior_label": "relab"})
        m = ref.merge(r, on=["species", "notes"], how="inner")
        if len(m) < 0.9 * len(ref) and not args.partial: continue
        if len(m) < 30: continue
        piv = m.pivot_table(index="filename", columns="run", values="relab", aggfunc="first").mode(axis=1)[0]
        pw = m.pivot_table(index="filename", columns="run", values="behavior_label", aggfunc="first").mode(axis=1)[0]
        k = Hs.join(piv.rename("new")).join(pw.rename("orig")).dropna()
        print(f"  [{arm}] n={len(k)} kappa(h1, writer)={cohen_kappa_score(k.h1, k.orig):.3f}  kappa(h1, reader)={cohen_kappa_score(k.h1, k.new):.3f}  kappa(writer, reader)={cohen_kappa_score(k.orig, k.new):.3f}")
    R.to_csv(ROOT / "data" / "relabel_from_notes" / "summary_eval.csv", index=False)


if __name__ == "__main__":
    main()
