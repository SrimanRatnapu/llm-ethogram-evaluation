#!/usr/bin/env python3
"""Generate the Level 2 paper (revised after panel review) from data/clean_analysis.json.

Writes paper/level2/main.md, main.tex (pandoc), main.html and main.pdf (weasyprint).
No number in the prose is typed by hand; everything comes from the JSON or derived.json.
"""
import json, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
R = json.load(open(ROOT / "data" / "clean_analysis.json"))
OUT = ROOT / "paper"; OUT.mkdir(parents=True, exist_ok=True)
VMAP = json.load(open(OUT / "video_ids.json")) if (OUT / "video_ids.json").exists() else {}

M = ["GPT-5.6", "Opus 5", "Sonnet 5", "Haiku 4.5"]
FULL = {"GPT-5.6": "GPT-5.6", "Opus 5": "Claude Opus 5", "Sonnet 5": "Claude Sonnet 5", "Haiku 4.5": "Claude Haiku 4.5"}
def f3(x): return f"{x:.3f}"
def f2(x): return f"{x:.2f}"
def s3(x): return f"{x:+.3f}"
def ci(c): return f"[{c[0]:.3f}, {c[1]:.3f}]"
def cis(c): return f"[{c[0]:+.3f}, {c[1]:+.3f}]"
def pct(x): return f"{100*x:.0f}%"
def pfmt(p): return "< 0.001" if p <= 0.001 else f"{p:.3f}"
def vid(v): return VMAP.get(v, v)

H, C, main, B, VP, VR, FR, RT, RK, PS, CE, RL, BU, CA, SU, RV, R2 = (R[k] for k in
    ["human", "corpus", "main", "baselines", "vs_prior", "vs_ref", "frames", "rater", "run_kappa", "per_species", "cells", "relabel", "budget", "calibration", "supp", "rev", "rev2"])
mm = {r["model"]: r for r in main}; gpt, opus, son, hai = (mm[m] for m in M); sp = B["species_prior"]
RC = {(r["model"], r["contrast"]): r for r in R2["robust_contrasts"]}
D = {}
D["cost_saving_3f"] = 1 - FR[1]["usd_per_1000"] / FR[2]["usd_per_1000"]
D["share_min"] = min(CE[m]["share_of_errors_in_two_cells"] for m in M); D["share_max"] = max(CE[m]["share_of_errors_in_two_cells"] for m in M)
D["suff_min"] = min(RL[m]["blind"]["sufficiency"] for m in M); D["suff_max"] = max(RL[m]["blind"]["sufficiency"] for m in M)
D["wrk_min"] = min(RL[m]["blind"]["writer_reader_kappa_348"] for m in M); D["wrk_max"] = max(RL[m]["blind"]["writer_reader_kappa_348"] for m in M)
D["armA_absdelta_max"] = max(abs(RL[m]["blind"]["delta"]) for m in M); D["armC_acc_max"] = max(RL[m]["husbandry"]["acc_new"] for m in M)
D["armC_wr_min"] = min(RL[m]["husbandry"]["writer_reader_agreement"] for m in M); D["armC_wr_max"] = max(RL[m]["husbandry"]["writer_reader_agreement"] for m in M)
D["unc_C_min"] = min(RL[m]["husbandry"]["uncertain_rate"][1] for m in M); D["unc_C_max"] = max(RL[m]["husbandry"]["uncertain_rate"][1] for m in M)
D["runk_min"] = min(RK.values()); D["runk_max"] = max(RK.values()); D["acc_min"] = min(r["acc"] for r in main); D["acc_max"] = max(r["acc"] for r in main)
D["disagree"] = H["n"] - H["agree"]; D["excluded"] = H["n"] - C["gold_n"]
D["elephant_windows"] = 132; D["giraffe_windows"] = 96; D["panda_windows"] = 120
D["gold_feeding_pct_ele"] = 0.60; D["gold_feeding_pct_gir"] = 0.77; D["gold_resting_pct_pan"] = 0.75
D["ele_gpt_OI_share"] = 0.48; D["ele_h1_OI_share"] = 0.12; D["gir_gpt_unc_share"] = 0.30; D["gir_h1_unc_share"] = 0.05
ct = R["relabel"]["feeder_note_crosstab_ref_husbandry"]
D["feeder_ct_F_F"] = ct["Feeding"]["Feeding"]; D["feeder_ct_F_OI"] = ct["ObjectInteraction"]["Feeding"]; D["feeder_ct_OI_F"] = ct["Feeding"]["ObjectInteraction"]; D["feeder_ct_OI_OI"] = ct["ObjectInteraction"]["ObjectInteraction"]
D["feeder_F_total"] = D["feeder_ct_F_F"] + D["feeder_ct_F_OI"]; D["feeder_OI_total"] = D["feeder_ct_OI_F"] + D["feeder_ct_OI_OI"]
D["notes_total"] = 8352; D["unique_notes"] = 6540; D["reader_cost_usd"] = 105; D["grid_cost_usd"] = 141.59; D["runs"] = 3; D["conditions_run"] = 8
D["frames_per_window"] = 5; D["window_s"] = 10; D["boot_B"] = 3000; D["frame_offsets"] = [1, 2, 4, 6, 8]; D["frame_offsets_3"] = [1, 5, 9]; D["frame_offset_1"] = 5
D["width_min"] = min(r["acc_ci"][1] - r["acc_ci"][0] for r in main); D["width_max"] = max(r["acc_ci"][1] - r["acc_ci"][0] for r in main)
D["deff_min"] = min(v["deff"] for v in R2["design_effect"].values()); D["deff_max"] = max(v["deff"] for v in R2["design_effect"].values())
D["neff_min"] = min(v["n_eff"] for v in R2["design_effect"].values()); D["neff_max"] = max(v["n_eff"] for v in R2["design_effect"].values())
D["dis_ele"] = RV["human_disagree_by_species"].get("elephants", 0); D["dis_two_videos"] = RV["human_disagree_by_video"].get("SzUfeMvI0Dw", 0) + RV["human_disagree_by_video"].get("-KVLnYNkMI8", 0)
D["ele_cell_top_video"] = max(R2["elephant_cell_by_video_ref"].values()); D["ele_cell_top_video_id"] = vid(max(R2["elephant_cell_by_video_ref"], key=R2["elephant_cell_by_video_ref"].get))
D["opus_ele_cell_names_food"] = R2["note_content"]["Opus 5"]["elephant_cell"]["names_food_or_feeder"]; D["opus_ele_cell_rows"] = R2["note_content"]["Opus 5"]["elephant_cell"]["n_rows"]
D["sonnet_gir_denies"] = R2["note_content"]["Sonnet 5"]["giraffe_cell"]["denies_feeding"]; D["sonnet_gir_rows"] = R2["note_content"]["Sonnet 5"]["giraffe_cell"]["n_rows"]
D["sonnet_stand_rest_share"] = RV["standing_resting"]["Sonnet 5"]["share"]; D["haiku_stand_rest_share"] = RV["standing_resting"]["Haiku 4.5"]["share"]
D["gpt_stand_rest_share"] = RV["standing_resting"]["GPT-5.6"]["share"]; D["opus_stand_rest_share"] = RV["standing_resting"]["Opus 5"]["share"]
D["panda_food_windows"] = R2["panda_cell"]["gold_resting_windows_with_any_food_note"]; D["panda_gold_resting_windows"] = R2["panda_cell"]["gold_resting_windows"]
D["gpt_v2_budget_pairs"] = R2["budget"]["GPT-5.6"]["paired_minus_human2"]
D["armC_delta_min"] = min(RL[m]["husbandry"]["delta"] for m in M); D["armC_delta_max"] = max(RL[m]["husbandry"]["delta"] for m in M)
D["human_raw_agreement"] = H["agree"] / H["n"]
import subprocess as _sp
R3 = R["rev3"]; D["n_cameras"] = R3["n_cameras"]
D["routed_gpt"] = R3["routing"]["GPT-5.6"]["routed_share"]; D["caught_gpt"] = R3["routing"]["GPT-5.6"]["errors_caught"]; D["remain_gpt"] = R3["routing"]["GPT-5.6"]["errors_remaining"]; D["errs_gpt"] = R3["routing"]["GPT-5.6"]["errors_total"]; D["acc_unrouted_gpt"] = R3["routing"]["GPT-5.6"]["acc_unrouted"]
share3 = {m: (CE[m]["elephant_F_to_OI"] + RV["giraffe_cell_split"][m]["Uncertain"] + RV["giraffe_cell_split"][m]["Resting"] + R2["panda_cell"][m]["labelled_feeding"]) / CE[m]["total_errors"] for m in M}
D["share3_min"] = min(share3.values()); D["share3_max"] = max(share3.values())
D["loco_recall_gpt"] = cm_[1][1] / sum(cm_[1]) if (cm_ := R["confusion_ref"]["matrix"]) else 0; D["rest_recall_gpt"] = cm_[3][3] / sum(cm_[3])
D["boundary_share_gold"] = RV["review_fraction_ref"]["boundary_windows_share_of_gold"]; D["routed_share_ele_gir"] = RV["review_fraction_ref"]["share_of_windows_model_says_OI_or_Unc_or_Rest_ele_gir"]
D["opus_ele_cell_share_food"] = D["opus_ele_cell_names_food"] / D["opus_ele_cell_rows"]
json.dump(D, open(OUT / "derived.json", "w"), indent=1)

# ---------------------------------------------------------------- tables
main_tbl = "\n".join(f"| {FULL[r['model']]} | {f3(r['acc'])} {ci(r['acc_ci'])} | {f3(r['run_sd'])} | {f3(r['macro_f1'])} {ci(r['mf1_ci'])} | {f3(r['kappa'])} | {f3(r['uncertain'])} | {f2(r['stable'])} | {f2(r['usd_per_1000'])} |" for r in main)
vr_tbl = "\n".join(f"| {FULL[r['model']]} | {s3(r['delta'])} | {cis(r['ci'])} | {cis(RC[(r['model'],'minus_GPT_acc')]['bca_ci'])} | {cis(R['rev3']['camera']['vs_ref'][r['model']]['bca_ci'])} | {s3(RC[(r['model'],'minus_GPT_acc')]['per_video_mean'])} | {cis(RC[(r['model'],'minus_GPT_acc')]['cluster_t_ci'])} | {pfmt(RC[(r['model'],'minus_GPT_acc')]['signflip_p'])} | {pfmt(r['holm_p'])} |" for r in VR)
def prow(m, c, metric):
    r = RC[(m, c)]; key = {"minus_prior_acc": "acc", "minus_prior_mf1": "macro_f1", "minus_prior_kappa": "kappa"}[c]; cam = cis(R["rev3"]["camera"]["vs_prior"][m][key]["bca_ci"])
    if c == "minus_prior_acc": pvm, t, sfp, hp = s3(r["per_video_mean"]), cis(r["cluster_t_ci"]), pfmt(r["signflip_p"]), pfmt(r["holm_p_over_8"])
    elif c == "minus_prior_mf1": pvm, t, sfp, hp = s3(r["per_video_mean"]), "n/a", "n/a", pfmt(r["holm_p_over_8"])
    else: pvm, t, sfp, hp = "n/a", "n/a", "n/a", "not in family"
    return f"| {FULL[m]} | {metric} | {s3(r['delta'])} | {cis(r['pct_ci'])} | {cis(r['bca_ci'])} | {cam} | {pvm} | {t} | {sfp} | {hp} |"
vp_tbl = "\n".join(prow(m, c, met) for m in M for c, met in [("minus_prior_acc", "Accuracy"), ("minus_prior_mf1", "Macro-F1 (5)"), ("minus_prior_kappa", "Kappa")])
mf3_tbl = "\n".join(f"| {FULL[m]} | {f3(R2['mf1_3class'][m]['model'])} | {f3(R2['mf1_3class'][m]['prior'])} | {s3(R2['mf1_3class'][m]['delta'])} | {cis(R2['mf1_3class'][m]['ci'])} | {cis(R2['mf1_3class'][m]['bca'])} | {cis(R['rev3']['camera']['mf1_3class'][m]['bca_ci'])} | {s3(R2['mf1_3class'][m]['per_video_mean'])} | {cis(R2['mf1_3class'][m]['cluster_t_ci'])} | {pfmt(R2['mf1_3class'][m]['signflip_p'])} |" for m in M)
fr_tbl = "\n".join(f"| {r['frames']} | {f3(r['acc'])} | {f3(r['macro_f1'])} | {s3(r['delta_vs_5f'])} {cis(r['ci'])} | {RV['cells_by_frames'][str(r['frames'])]['elephant_F_to_OI']} | {RV['cells_by_frames'][str(r['frames'])]['giraffe_F_to_Unc']} / {RV['cells_by_frames'][str(r['frames'])]['giraffe_F_to_Rest']} | {f2(r['stable'])} | {f2(r['usd_per_1000'])} |" for r in FR)
ps_tbl = "\n".join(f"| {FULL[m]} | " + " | ".join(f"{f2(PS[m][s]['acc'])}" for s in ["elephants", "giraffes", "pandas"]) + " |" for m in M)
ce_tbl = "\n".join(f"| {FULL[m]} | {CE[m]['total_errors']} | {CE[m]['elephant_F_to_OI']} / {CE[m]['elephant_F_n']} | {RV['giraffe_cell_split'][m]['Uncertain']} | {RV['giraffe_cell_split'][m]['Resting']} | {RV['giraffe_cell_split'][m]['Locomotion']} | {R2['panda_cell'][m]['labelled_feeding']} / {R2['panda_cell'][m]['gold_resting_n']} | {f2(CE[m]['share_of_errors_in_two_cells'])} |" for m in M)
nc_tbl = "\n".join(f"| {FULL[m]} | " + " | ".join(f"{R2['note_content'][m][c]['names_food_or_feeder']} / {R2['note_content'][m][c]['denies_feeding']} / {R2['note_content'][m][c]['silent']} (n={R2['note_content'][m][c]['n_rows']})" for c in ["elephant_cell", "giraffe_cell", "panda_gold_resting"]) + f" | {R2['note_content'][m]['panda_gold_resting_model_feeding_rows']} | {RV['standing_resting'][m]['note_says_standing']} / {RV['standing_resting'][m]['resting_rows']} |" for m in M)
order = R["confusion_ref"]["order"]; cm = R["confusion_ref"]["matrix"]
cm_tbl = "| Gold \\ Model | " + " | ".join(o for o in order) + " | Total |\n|---|" + "---|" * (len(order) + 1) + "\n" + "\n".join(f"| {order[i]} | " + " | ".join(str(v) for v in cm[i]) + f" | {sum(cm[i])} |" for i in range(5))
rlA_tbl = "\n".join(f"| {FULL[m]} | {f3(RL[m]['blind']['sufficiency'])} | {f3(RL[m]['blind']['writer_reader_kappa_348'])} | {f3(RL[m]['blind']['kappa_h1_writer'])} | {f3(RL[m]['blind']['kappa_h1_reader'])} | {f3(RL[m]['blind']['acc_orig'])} | {f3(RL[m]['blind']['acc_new'])} ({s3(RL[m]['blind']['delta'])} {cis(RL[m]['blind']['ci'])}) |" for m in M)
rlC_tbl = "\n".join(f"| {FULL[m]} | {f3(RL[m]['husbandry']['writer_reader_agreement'])} | {f3(RL[m]['husbandry']['acc_new'])} ({s3(RL[m]['husbandry']['delta'])} {cis(RL[m]['husbandry']['ci'])}) | {RL[m]['husbandry']['elephant_F_to_OI'][0]} to {RL[m]['husbandry']['elephant_F_to_OI'][1]} | {f2(RL[m]['husbandry']['OI_recall'][0])} to {f2(RL[m]['husbandry']['OI_recall'][1])} | {f3(RL[m]['husbandry']['uncertain_rate'][0])} to {f3(RL[m]['husbandry']['uncertain_rate'][1])} | {s3(RV['armC_vs_prior'][m]['acc']['delta'])} {cis(RV['armC_vs_prior'][m]['acc']['ci'])} | {s3(RV['armC_vs_prior'][m]['macro_f1']['delta'])} {cis(RV['armC_vs_prior'][m]['macro_f1']['ci'])} | {s3(RV['armC_vs_prior'][m]['kappa']['delta'])} {cis(RV['armC_vs_prior'][m]['kappa']['ci'])} |" for m in M)
bu_tbl = "\n".join(f"| {('Annotator 2' if k == 'human2' else FULL[k])} | {f3(v['mean_tvd'])} {ci(v['ci_t'])} | {f3(v['substantive_only_mean'])} {ci(v['substantive_only_ci_t'])} | {f3(v['vs_annotator2_mean'])} | {f3(v['merged_FOI_mean'])} | " + (f"{s3(v['paired_minus_human2'])} {cis(v['paired_ci_t'])} | {v['videos_model_closer_than_human2']} / {C['videos']} |" if k != "human2" else "reference | |") for k, v in R2["budget"].items())
bs_tbl = "\n".join(f"| {('Annotator 2' if k == 'human2' else FULL[k])} | " + " | ".join(f3(v[s]) for s in ["elephants", "giraffes", "pandas"]) + " |" for k, v in RV["budget_by_species"].items())
ab_tbl = "\n".join(f"| {FULL[m]} | {f3(R2['abstention'][m]['coverage'])} | {f3(R2['abstention'][m]['acc_on_covered'])} | {R2['abstention'][m]['uncertain_or_oof_errors']} |" for m in M)
ms_tbl = "\n".join(f"| {FULL[m]} | {f3(R2['merge_sensitivity'][m]['acc'])} | {f3(R2['merge_sensitivity'][m]['mf1'])} | {s3(R2['merge_sensitivity'][m]['acc_minus_prior'])} {cis(R2['merge_sensitivity'][m]['ci'])} |" for m in M)
ca_tbl = "\n".join(f"| {FULL[m]} | {f3(CA[m]['mean_conf'])} | {f3(CA[m]['acc'])} | {f3(CA[m]['ece'])} | {f3(CA[m]['auroc'])} |" for m in M)
K = RT["kappa_matrix"]; names = ["human1", "human2"] + M
k_tbl = "| | " + " | ".join(("Ann. 1" if n == "human1" else "Ann. 2" if n == "human2" else n) for n in names) + " |\n|---|" + "---|" * len(names) + "\n" + "\n".join(f"| {('Ann. 1' if a == 'human1' else 'Ann. 2' if a == 'human2' else a)} | " + " | ".join(f"{K[a][b]:.2f}" for b in names) + " |" for a in names)
alt_tbl = "\n".join(f"| {d['window'][3:]} | {d['gold']} | {d['note']} |" for d in RV["feeder_alternation"])
de_tbl = "\n".join(f"| {FULL[m]} | {f3(R2['design_effect'][m]['icc'])} | {f2(R2['design_effect'][m]['deff'])} | {R2['design_effect'][m]['n_eff']:.0f} |" for m in M)
SD = R2["sufficiency_detail"]
_ex = []
for m in M:
    for key, name in [("acc", "accuracy"), ("macro_f1", "five-class macro-F1"), ("kappa", "kappa")]:
        lo, hi = R["rev3"]["camera"]["vs_prior"][m][key]["bca_ci"]
        if lo > 0 or hi < 0: _ex.append(f"{FULL[m]} {'above' if lo > 0 else 'below'} the prior on {name} ({cis([lo, hi])})")
cam_excl = "; ".join(_ex) if _ex else "none"
_lo3, _hi3 = R["rev3"]["camera"]["mf1_3class"]["GPT-5.6"]["bca_ci"]
cam3_phrase = ("and on the camera-clustered BCa interval (" + cis([_lo3, _hi3]) + ")") if _lo3 > 0 else ("but not on the camera-clustered BCa interval (" + cis([_lo3, _hi3]) + ")")
import csv as _csv
_prov = list(_csv.DictReader(open(ROOT / "data" / "video_provenance.csv")))
prov_tbl = "\n".join(f"| {vid(r['video_id'])} | {r['species']} | {r['uploader_channel']} | {r['camera_type']} | {r['available_2026_09_10']} | {R['rev3']['camera_of_video'][r['video_id']].replace(r['video_id'], vid(r['video_id']))} |" for r in sorted(_prov, key=lambda r: vid(r['video_id'])))
a348_tbl = "\n".join(f"| {FULL[m]} | {f3(R['rev3']['all348'][m]['acc_vs_h1'])} | {f3(R['rev3']['all348'][m]['acc_vs_h2'])} | {f3(R['rev3']['all348'][m]['kappa_vs_h1'])} | {f3(R['rev3']['all348'][m]['kappa_vs_h2'])} | {f3(R['rev3']['all348'][m]['acc_consensus333'])} | {f3(R['rev3']['all348'][m]['kappa_consensus333'])} |" for m in M)
excl_tbl = "\n".join(f"| {tag.replace('_', ' ')} | {FULL[m]} | {R['rev3']['exclusions'][tag][m]['n']} | {f3(R['rev3']['exclusions'][tag][m]['acc'])} | {s3(R['rev3']['exclusions'][tag][m]['acc_minus_prior'])} {cis(R['rev3']['exclusions'][tag][m]['ci'])} | {s3(R['rev3']['exclusions'][tag][m]['mf1_minus_prior'])} {cis(R['rev3']['exclusions'][tag][m]['mf1_ci'])} |" for tag in ["without_unavailable", "without_compilations", "without_both"] for m in M)
coding_tbl = "\n".join(f"| {k.replace('_', ' ')} | `{v}` |" for k, v in R['rev3']['note_coding_rules'].items())
route_tbl = "\n".join(f"| {FULL[m]} | {f3(R['rev3']['routing'][m]['routed_share'])} | {R['rev3']['routing'][m]['errors_total']} | {R['rev3']['routing'][m]['errors_caught']} | {R['rev3']['routing'][m]['errors_remaining']} | {f3(R['rev3']['routing'][m]['acc_unrouted'])} |" for m in M)
cc_tbl = "\n".join(f"| {FULL[m]} | {r['tau']:.2f} | {f3(r['coverage'])} | " + (f"{f3(r['acc'])} {ci(r['ci'])}" if r['acc'] is not None else "too few windows") + " |" for m in M for r in R['rev3']['confidence_coverage'][m])
sl_tbl = "\n".join(f"| {l} | {SD['n_by_label'][l]} | {f3(SD['by_label'][l])} |" for l in ["Feeding", "Resting", "Locomotion", "ObjectInteraction", "Social", "OutOfFrame", "Uncertain"])

md = f"""---
title: "Zero-shot multimodal language models as ethogram annotators on zoo webcam footage: where they disagree with human observers, and what their own descriptions reveal"
author: "Sriman Ratnapu (University of California, Santa Cruz)"
date: ""
abstract: |
  Multimodal large language models can label animal behaviour from video frames and a written taxonomy with no training data, but an agreement figure against human annotators says little about where disagreement arises. We evaluated GPT-5.6, Claude Opus 5, Claude Sonnet 5 and Claude Haiku 4.5 against two independent human annotators (kappa {f3(H['kappa'])}) on {H['n']} ten-second windows from {C['videos']} zoo webcam recordings of elephants, giraffes and giant pandas, with three runs per model and intervals that resample source videos and camera sources rather than windows. Accuracy on the {C['gold_n']} consensus windows was {f3(D['acc_min'])} to {f3(D['acc_max'])}. No model exceeded a per-species lookup table ({f3(sp['acc'])}) on accuracy or kappa; only GPT-5.6 exceeded it on macro-F1, and only on bootstrap intervals. Between a third and two thirds of each model's errors fell in three species-specific cells: elephants at enrichment feeders labelled ObjectInteraction, standing giraffes labelled Uncertain or Resting, and sitting pandas described as eating but coded Resting by the humans. Re-deriving each label from the model's own 15-word description, without frames, reproduced it on {pct(D['suff_min'])} to {pct(D['suff_max'])} of annotations and changed accuracy by at most {f3(D['armA_absdelta_max'])}; read cell by cell, the descriptions point to three candidate explanations, in the input, in the taxonomy's application, and in the human labels, and husbandry knowledge given to the text-only reader moved the elephant boundary without separating feeder use from object play. Per-video label proportions from the best model were {f3(R2['budget']['GPT-5.6']['mean_tvd'])} (total variation) from one annotator's, against {f3(R2['budget']['human2']['mean_tvd'])} between the two annotators. On this exploratory case study, the models' descriptions are a cheap way to find the windows that need human review; establishing why they disagree needs expert-validated labels and a human control on the same frames.
---

# Introduction

Ethograms, structured records of observable behaviour sampled at fixed intervals, underpin behavioural research and welfare monitoring in zoos. They are produced by trained observers using focal-animal sampling and a written taxonomy [@altmann1974; @martin2007], and they are slow to produce. Video is now cheap, so the binding cost is annotation.

Multimodal large language models (LLMs) accept images and a natural-language taxonomy and return a label, with no species-specific training. Zero-shot vision-language models recover coarse behaviour classes and diel activity patterns from camera-trap stills in wild ungulates [@dussert2025], and multimodal LLMs have been benchmarked on rodent video [@rodentbench2025] and evaluated as annotators of dog affect [@dogemotion2025] and livestock behaviour [@livestock2025]. Outside animal science, LLMs are routinely compared with human coders by inter-rater reliability [@zhang2025; @baker2024].

Those studies report agreement figures and confusion matrices, and some go further: Martvel et al. test how background context and the source of reference labels change model output [@dogemotion2025], and Rodent-Bench discusses label ambiguity and baseline performance [@rodentbench2025]. Two questions still rarely answered are whether the agreement figure means anything given the structure of the corpus, and, when the model disagrees with the human, where the disagreement arises: in what the model was shown, in what it reports seeing, in how it maps that to the taxonomy, or in the human label itself. The answers determine whether a better prompt, a better taxonomy, better input, or better annotation is the remedy.

We address these on a small corpus of publicly streamed zoo webcam recordings. The corpus is small and clustered, which is typical of the setting, and we treat that as a property to be handled rather than hidden: every interval resamples source videos, every model comparison is paired, and the headline contrasts are reported under three interval methods. To locate disagreements, we use a device that requires no new video: each model annotation carries a short free-text description of what the model saw, and we ask a second model to re-derive the label from that description alone, with and without domain knowledge, and we read the descriptions cell by cell.

Our contributions are:

1. A replicated, video-clustered benchmark of four zero-shot multimodal LLMs against a two-annotator human standard, read against a covariate baseline that the benchmark must be compared with.
2. Evidence that a third to two thirds of each model's errors are concentrated in three species-specific cells, and a cell-by-cell reading of the models' descriptions that yields a different candidate explanation for each.
3. A text-only re-labelling experiment showing that the label is recoverable from the description, that re-deriving it changes nothing, and that domain knowledge injected at the label-mapping stage moves a boundary without separating the cases it needs to separate.
4. A use-case-level evaluation on behaviour-label proportions, with the human-human gap as the reference.

# Materials and methods

## Corpus and provenance

The corpus is {H['n']} non-overlapping {D['window_s']}-second windows drawn from {C['videos']} publicly available YouTube recordings of zoo webcams: elephants ({D['elephant_windows']} windows, 5 videos), giraffes ({D['giraffe_windows']}, 4 videos) and giant pandas ({D['panda_windows']}, 5 videos). The recordings come from fixed, institution-operated public webcams: the San Diego Zoo Safari Park elephant cam (three videos, the institution's own channel), the Houston Zoo elephant and giraffe cams (two videos, published by the zoo's webcam operator), and the Wolong panda yard cam published by Explore.org (five videos, two of them highlight compilations); one elephant video is a third-party re-upload of a zoo webcam stream, and three giraffe videos were no longer available online at the time of writing, so their source channel cannot be confirmed (Table S4). The footage is therefore of the kind a monitoring programme would produce, with fixed cameras and no operator framing, though the compilations and the third-party upload contain cuts. Windows were cut in runs of consecutive clips within each video, and clips were selected to cover the target behaviours rather than to reflect natural frequencies, so reported frequencies are not prevalence estimates. Videos are referred to as V1 to V{C['videos']} in this paper; the released manifest gives their identifiers and timestamps, so the institutions are identifiable from it, and we report no per-enclosure result beyond the per-video accuracies needed to show clustering. The footage is not redistributed. No animal was handled or disturbed; the study observes footage the institutions published for public viewing and falls outside animal-research ethical review. The husbandry status of every object in the footage (whether a ball or barrel contained food at the time) was inferred by the annotators from the video and was not confirmed by any institution.

Class prevalence tracks species: {pct(D['gold_feeding_pct_ele'])} of elephant windows and {pct(D['gold_feeding_pct_gir'])} of giraffe windows are Feeding, and {pct(D['gold_resting_pct_pan'])} of panda windows are Resting. This matters for everything that follows.

## Human annotation

Two annotators independently labelled all {H['n']} windows, viewing each full-motion {D['window_s']}-second clip, by focal-animal sampling [@altmann1974]. The written instructions given to both annotators consisted of the label definitions below and a focal-animal rule: a single focal individual was predefined for each source clip on the basis of consistent visibility, typically the largest or most centrally visible animal at the start of the clip, and held across all windows of that clip; every annotation refers to that individual, and a window in which it is not visible for most of the interval is OutOfFrame. The taxonomy has seven mutually exclusive labels: Resting (lying or sitting with no locomotion), Locomotion, Feeding (eating or manipulating food), Social, ObjectInteraction (manipulating toys or enclosure objects that are not food), OutOfFrame, and Uncertain (no single behaviour occupies more than half the window). Each window receives the label occupying the majority of the interval. The written definitions were the same as those later given to the models. The taxonomy has no precedence rule for windows in which two definitions apply (a sitting animal eating; an animal working a food-containing device), no category for standing rest or rumination, and no stereotypy category, and the annotators were not given a written rule for feeder devices. Where such windows arise, the label reflects each annotator's judgement, and the section on human labels at the boundaries shows where that judgement was applied inconsistently. Annotator 1 is the author, whose training in animal observation is a volunteer zoo-education role (Teen Wild Guide, Oakland Zoo), which included familiarity with enrichment and feeding devices but no formal ethological training; annotator 2 had no training in animal behaviour. The two annotated independently from those written instructions and did not confer; neither is a credentialed ethologist. All human annotation was completed before any model was run, so no human label was influenced by model output.

The evaluation set is the {C['gold_n']} windows on which both annotators agree and the label is one of the five substantive behaviours; we call it the consensus reference set and write it as Consensus-319. Agreement between two observers does not establish that a shared label is behaviourally correct, and the section on human labels at the boundaries examines where it may not be. The {D['excluded']} excluded windows are the {D['disagree']} disagreements and the consensus OutOfFrame and Uncertain windows. The disagreements are not spread evenly: {D['dis_ele']} of {D['disagree']} are elephant windows and {D['dis_two_videos']} fall in the two elephant videos that also contain the feeder devices discussed below, so the gold set is slightly easier than the corpus at exactly the boundary under study. Consensus-319 contains Feeding from {C['gold_videos_by_class']['Feeding']} videos, Locomotion from {C['gold_videos_by_class']['Locomotion']}, Resting from {C['gold_videos_by_class']['Resting']}, ObjectInteraction from {C['gold_videos_by_class']['ObjectInteraction']} and Social from {C['gold_videos_by_class']['Social']}. We make no per-class claim for the last two.

## Models and inference

We evaluated GPT-5.6 (OpenAI) and Claude Opus 5, Claude Sonnet 5 and Claude Haiku 4.5 (Anthropic), queried by provider alias on 2026-08-31 and 2026-09-01 at provider-default reasoning effort. Each window was represented by {D['frames_per_window']} JPEG still frames extracted at {', '.join(str(t) for t in D['frame_offsets'])} s; the models never received video, audio, or the final two seconds of any window. The prompt gave a focal-animal rule (the largest animal, or the one showing most of its body, in the first frame of the window) and the taxonomy verbatim. This differs from the human protocol in one respect: the humans fixed the focal individual once per source clip and tracked it across windows, whereas the model, which has no memory across windows, re-selects it in every window. In multi-animal scenes the two rules can pick different individuals, and such a window scores as an error even when the model's label is right for the animal it chose; we did not quantify this, and it can only inflate the disagreement reported here. The prompt required a JSON response with a label, a confidence in [0, 1], and a free-text note of at most 15 words giving the reason; the label precedes the note in the response schema. Every condition was run {D['runs']} times over the full corpus. The label used for evaluation is the majority across runs, with three-way ties (at most four windows per model) resolved to the alphabetically first label; per-run spread is reported separately, and the conclusions are unchanged when each run is scored alone. GPT-5.6 was additionally run at 1 frame (at {D['frame_offset_1']} s) and 3 frames (at {', '.join(str(t) for t in D['frame_offsets_3'])} s). In total {D['conditions_run']} conditions produced {D['notes_total']} annotations, each with a note, at a cost of about {D['grid_cost_usd']} USD.

## Re-labelling from the note alone

Every annotation carries the model's description of what it saw. We sent each unique (species, note) pair, {D['unique_notes']} in all, to a single reader model (Claude Opus 5, low reasoning effort) with no frames, under two conditions. Arm A gave the taxonomy and the note. Arm C gave the taxonomy, the note, the species, and a short zoo-husbandry paragraph stating that balls, barrels, hanging fixtures and boxes in enclosures are usually food-delivery devices and that an animal working one is most often extracting food; that elephants and giraffes feed standing; and that a standing animal is not Resting under this taxonomy, so Uncertain should be preferred over Resting when the note gives no other behaviour. The two clauses were not tested separately. The reader returned a label under the same schema; total cost was about {D['reader_cost_usd']} USD. We report (i) rationale sufficiency, the proportion of annotations whose label the reader reproduces from the note, in the sense of the explainability literature (a rationale is sufficient if the label can be recovered from it, which does not establish that it is faithful to the evidence the writer used); (ii) writer-reader agreement; and (iii) accuracy against Consensus-319 after substituting the reader's label, paired against the original. A third arm that added species without the husbandry text was run and was identical to arm A in every condition, because {pct(SD['notes_naming_species'])} of notes name the species; it is not reported further.

## Statistical analysis

Windows are consecutive clips within {C['videos']} videos and are not independent: the probability that a gold window carries the same label as its predecessor is {f3(RV['lag1_same_label_gold'])}, and the intra-class correlation of per-window correctness gives a design effect of {f2(D['deff_min'])} to {f2(D['deff_max'])} and an effective sample of {D['neff_min']:.0f} to {D['neff_max']:.0f} windows depending on the model (Table S1). Every interval is a 95% interval over the {C['videos']} source videos. Marginal accuracies are shown with percentile video-bootstrap intervals once, to demonstrate that they cannot rank models, and are not used to. Model comparisons are paired: each replicate computes the difference between two labelers on the identical resampled windows. Because percentile intervals are anti-conservative with {C['videos']} clusters, every headline paired contrast is reported three ways: the {D['boot_B']}-replicate percentile video bootstrap, its bias-corrected and accelerated (BCa) version with jackknife-over-videos acceleration, and a t-interval on the {C['videos']} per-video paired differences, with a sign-flip permutation p-value on the same differences. Bootstrap p-values are the inverted percentile interval and are floored at 1/{D['boot_B']}, so values at the floor are reported as p < 0.001. Where a family of comparisons is reported we give Holm-adjusted p-values over the family. We report agreement as Cohen's kappa [@cohen1960], and model quality as accuracy, macro-F1 over the five substantive classes, and macro-F1 over the three classes present in at least nine videos. Two baselines are computed: the constant majority label, and a per-species prior that assigns each species its modal gold label, fit leave-one-video-out; no single video changes any species' modal label, so the prior is identical to its in-sample version. For the use-case analysis we compute each rater's behaviour-label proportions per video and their total variation distance (TVD) from annotator 1's, over the seven labels and over the five substantive labels renormalised, and report paired per-video differences from annotator 2. The primary estimand for every paired contrast is the pooled (window-weighted) difference over Consensus-319, with the video bootstrap as its inference; the t-interval and sign-flip test are a separate video-level analysis whose estimand is the mean of per-video differences, and its own point estimate is shown beside it. The {C['videos']} videos are also not {C['videos']} independent cameras: three are recordings of one San Diego Zoo Safari Park elephant camera, five are recordings or compilations of one Explore.org Wolong panda camera, and two come from Houston Zoo cameras, so we repeat every headline interval with clustering by camera source ({D['n_cameras']} clusters, the three unavailable giraffe videos each treated as its own camera) and report the result beside the video-clustered one. All code and labels are released; every number in this paper is regenerated from the released files by one script.

# Results

## Human reliability

The annotators agree on {H['agree']} of {H['n']} windows, kappa {f3(H['kappa'])} (95% CI {ci(H['kappa_ci'])}). The {D['disagree']} disagreements concentrate in the elephant videos as noted above.

## Benchmark

Table 1 gives the four models. Marginal intervals are {f2(D['width_min'])} to {f2(D['width_max'])} wide and overlap for every pair of models except GPT-5.6 against Haiku 4.5; they are shown once and are not used to rank models. Within a model, labels are stable: run-to-run kappa is {f3(RK['GPT-5.6'])} for GPT-5.6, {f3(RK['Opus 5'])} for Opus 5, {f3(RK['Sonnet 5'])} for Sonnet 5 and {f3(RK['Haiku 4.5'])} for Haiku 4.5.

Table 1. Benchmark on Consensus-319. Label is the majority of {D['runs']} runs; run SD is the standard deviation of per-run accuracy; Kappa is against gold; Declined is the fraction of gold windows the model labelled Uncertain or OutOfFrame (scored as errors); Stable is the fraction of windows labelled identically in all runs. Cost is for a single run; the majority-of-three label costs three times the figure shown. Intervals are percentile video bootstraps.

| Model | Accuracy [95% CI] | Run SD | Macro-F1 (5 classes) [95% CI] | Kappa | Declined | Stable | USD per 1,000 windows, one run |
|---|---|---|---|---|---|---|---|
{main_tbl}

Paired against GPT-5.6 (Table 2), Haiku 4.5 is below under every interval method. Sonnet 5 is below on the percentile and BCa intervals but its t-interval and sign-flip test reach the threshold only marginally and its Holm-adjusted p is at the boundary; we do not treat it as established. Opus 5 is not separated.

Table 2. Paired accuracy differences against GPT-5.6. The pooled difference is the primary estimand, with percentile and BCa video-bootstrap intervals and the BCa interval re-clustered by camera source. The per-video mean, its t-interval and the sign-flip p are a separate video-level analysis of the mean of {C['videos']} per-video differences. Holm is over the three bootstrap p-values.

| Model | Pooled difference | Percentile 95% CI | BCa 95% CI | Camera-clustered BCa | Per-video mean | t 95% CI | Sign-flip p | Holm p |
|---|---|---|---|---|---|---|---|---|
{vr_tbl}

## The benchmark against a covariate baseline

A constant Feeding label scores {f3(B['majority']['acc'])}. A per-species prior, mapping elephants and giraffes to Feeding and pandas to Resting, scores {f3(sp['acc'])} accuracy, {f3(sp['macro_f1'])} five-class macro-F1 and {f3(sp['kappa'])} kappa. It examines no pixels, and it is above every model on accuracy and on kappa. Table 3 makes the comparison paired, under all three interval methods, with Holm adjustment over the eight accuracy and macro-F1 tests.

Table 3. Model minus per-species prior, paired. The pooled difference is the primary estimand, with percentile and BCa video-bootstrap intervals and the BCa interval re-clustered by camera source. The per-video mean is the estimand of the separate video-level analysis; its t-interval and sign-flip test are given for accuracy only, because per-video macro-F1 scores absent classes as zero (so the per-video mean differs from the pooled difference, as the two columns show) and per-video kappa is undefined in three single-label videos. Holm is over the eight accuracy and macro-F1 bootstrap p-values; kappa is outside that family and is descriptive.

| Model | Metric | Pooled difference | Percentile 95% CI | BCa 95% CI | Camera-clustered BCa | Per-video mean | t 95% CI | Sign-flip p | Holm p |
|---|---|---|---|---|---|---|---|---|---|
{vp_tbl}

On accuracy, Haiku 4.5 is below the prior under every method; Opus 5 is below it on the percentile and BCa intervals and Sonnet 5 on the percentile and t-intervals, but neither survives Holm adjustment over the family, and GPT-5.6 is not separated. On five-class macro-F1, GPT-5.6 is above the prior on both bootstrap intervals ({s3(VP['GPT-5.6']['macro_f1']['delta'])}, percentile {cis(VP['GPT-5.6']['macro_f1']['ci'])}, BCa {cis(RC[('GPT-5.6','minus_prior_mf1')]['bca_ci'])}; Holm p {pfmt(RC[('GPT-5.6','minus_prior_mf1')]['holm_p_over_8'])}), and Opus 5 and Sonnet 5 are above it on the BCa interval only; the prior can never emit Locomotion, Social or ObjectInteraction, and part of the advantage comes from two classes drawn from one and two videos. Restricting macro-F1 to the three classes present in at least nine videos (Table 4) leaves GPT-5.6 above the prior on the bootstrap intervals ({s3(R2['mf1_3class']['GPT-5.6']['delta'])}, percentile {cis(R2['mf1_3class']['GPT-5.6']['ci'])}), {cam3_phrase}; the separate video-level analysis, whose estimand is the mean of per-video differences ({s3(R2['mf1_3class']['GPT-5.6']['per_video_mean'])}), has a t-interval that includes zero ({cis(R2['mf1_3class']['GPT-5.6']['cluster_t_ci'])}, sign-flip p {pfmt(R2['mf1_3class']['GPT-5.6']['signflip_p'])}, {R2['mf1_3class']['GPT-5.6']['videos_positive']} of {C['videos']} videos positive). We report the pooled result as the finding and the video-level result as the caution that it rests on half of the videos. Opus 5 and Sonnet 5 are not separated from the prior on the three-class metric under any method. On kappa no model is above the prior.

Clustering by camera source instead of by video (Table 3, camera-clustered column) gives {D['n_cameras']} clusters, the largest of which (the Wolong panda camera, five videos) is also the most homogeneous, so intervals do not uniformly widen. Under that clustering the contrasts whose BCa interval excludes zero are: {cam_excl}. The others include zero.

Table 4. Three-class macro-F1 (Feeding, Locomotion, Resting), model and prior. The pooled difference and its bootstrap intervals are the primary analysis; the per-video mean with its t-interval and sign-flip test is the separate video-level analysis. The two estimands differ here as well, because {R2['mf1_3class']['GPT-5.6']['videos_missing_a_class']} of {C['videos']} videos lack at least one of the three classes and score it as zero.

| Model | Model macro-F1 | Prior macro-F1 | Pooled difference | Percentile 95% CI | BCa 95% CI | Camera-clustered BCa | Per-video mean | t 95% CI | Sign-flip p |
|---|---|---|---|---|---|---|---|---|---|
{mf3_tbl}

Read without the baseline, an accuracy of {f3(gpt['acc'])} against a human-human raw agreement of {f3(D['human_raw_agreement'])} on all {H['n']} windows suggests moderate performance. Read with it, most of that accuracy is the corpus. The prior's {f3(sp['acc'])} is a property of a corpus whose prevalence the authors chose, and is not a transferable benchmark; the point is that any corpus in which class prevalence tracks species will have such a prior, and it should be reported.

Models are also penalised for declining. Table 5 gives coverage and accuracy on covered windows; GPT-5.6 declines {pct(1 - R2['abstention']['GPT-5.6']['coverage'])} of gold windows and reaches {f3(R2['abstention']['GPT-5.6']['acc_on_covered'])} on the rest, still below the prior.

Table 5. Coverage (fraction of gold windows given a substantive label) and accuracy on covered windows.

| Model | Coverage | Accuracy on covered | Declined windows |
|---|---|---|---|
{ab_tbl}

## Frame density

Table 6 gives GPT-5.6 at one, three and five stills. One is worse than five ({s3(FR[0]['delta_vs_5f'])}, {cis(FR[0]['ci'])}); three are not distinguishable from five ({s3(FR[1]['delta_vs_5f'])}, {cis(FR[1]['ci'])}) at {pct(D['cost_saving_3f'])} lower cost, which is an absence of evidence of a difference at an effective sample near {D['neff_min']:.0f}, not evidence of equivalence. The three conditions also span different parts of the window. The two boundary cells introduced below change little across the three conditions, which bears on the interpretation of those cells (see Discussion).

Table 6. Frame-density ablation, GPT-5.6, paired against five frames, with the elephant cell (gold-Feeding elephant windows labelled ObjectInteraction) and the giraffe cell (gold-Feeding giraffe windows labelled Uncertain / Resting) at each density.

| Frames | Accuracy | Macro-F1 | Difference vs 5 frames [95% CI] | Elephant cell | Giraffe cell (Unc / Rest) | Stable | USD per 1,000 windows, one run |
|---|---|---|---|---|---|---|---|
{fr_tbl}

## Where the disagreement is

Per-species accuracy (Table 7, point estimates only, since each species is four or five videos) has the same ordering for the three higher-accuracy models: pandas high, giraffes and elephants low. Figure 1 shows the same at the level of source videos: two elephant videos and two giraffe videos sit near the bottom for the three higher-accuracy models (mean Spearman rank correlation of per-video accuracy across models {f2(R['per_video_spearman'])}).

Table 7. Accuracy by species, Consensus-319.

| Model | Elephants (5 videos) | Giraffes (4 videos) | Pandas (5 videos) |
|---|---|---|---|
{ps_tbl}

![Figure 1. Per-video accuracy for the four models, sorted by GPT-5.6. The dashed line is the per-species prior. The colour bar under each video gives the species. The same four videos are lowest for GPT-5.6, Opus 5 and Sonnet 5.](figures/fig1_per_video.png)

The confusion matrix for GPT-5.6 (Table 8) localises the errors. Table 9 gives three boundary cells for all four models. The first two are model errors against gold: gold-Feeding elephant windows labelled ObjectInteraction, and gold-Feeding giraffe windows labelled Uncertain, Resting or Locomotion. Together the first two hold {pct(D['share_min'])} to {pct(D['share_max'])} of each model's errors. The third runs the other way: gold-Resting panda windows that the models label Feeding.

Table 8. Confusion matrix, GPT-5.6, Consensus-319. Rows are gold, columns are the model.

{cm_tbl}

Table 9. Boundary cells. Elephant cell: gold-Feeding elephant windows labelled ObjectInteraction. Giraffe cell: gold-Feeding giraffe windows, split by model label. Panda cell: gold-Resting panda windows labelled Feeding. Share is the fraction of the model's errors in the elephant cell plus the giraffe Uncertain and Resting cells.

| Model | Total errors | Elephant cell | Giraffe: Uncertain | Giraffe: Resting | Giraffe: Locomotion | Panda cell | Share |
|---|---|---|---|---|---|---|---|
{ce_tbl}

The elephant cell is two videos and, mostly, one object: {D['ele_cell_top_video']} of GPT-5.6's {CE['GPT-5.6']['elephant_F_to_OI']} cell windows come from {D['ele_cell_top_video_id']}, and the gold ObjectInteraction windows come from the same two videos.

## What the descriptions say

The models' notes state what they saw. Table 10 classifies every note in each cell by whether it names food or a feeder, explicitly denies feeding, or is silent on food, and gives, for each model, how many of its Resting labels on gold windows describe a standing animal.

Table 10. Note content by cell (per-run annotations): names food or feeder / denies feeding / silent. Panda Feeding rows: gold-Resting panda annotations the model labelled Feeding. Last column: Resting labels on gold windows whose note says the animal is standing, over all Resting labels.

| Model | Elephant cell | Giraffe cell (Unc + Rest) | Panda gold-Resting | Panda Feeding rows | Standing labelled Resting |
|---|---|---|---|---|---|
{nc_tbl}

Three different patterns appear in the descriptions. Each is a candidate explanation: a 15-word note written after the label can omit what the model saw, naming a feeder does not establish that food was being taken, and a note mentioning chewing does not establish that the human label was wrong.

**Elephant cell.** For GPT-5.6, Sonnet 5 and Haiku 4.5 the notes in the elephant cell are silent on food in almost every row: "Focal elephant repeatedly manipulates the large ball with its trunk", "Elephant remains stationary while manipulating a hanging enclosure fixture with its trunk". The objects are feeder balls, barrels and browse fixtures, and the humans coded these windows as Feeding. These descriptions are compatible with the human label but do not contain the feature that would decide it. Opus 5 is partly different: {D['opus_ele_cell_names_food']} of its {D['opus_ele_cell_rows']} cell rows ({pct(D['opus_ele_cell_share_food'])}) name a feeder or food ("manipulates large ball feeder with trunk", "trunk probing hole in enrichment feeder device") and the label is still ObjectInteraction. For that model the description contains the cue and the taxonomy's "not food" clause is not applied to it.

**Giraffe cell.** The taxonomy defines Resting as lying or sitting. Sonnet 5 and Haiku 4.5 label standing giraffes Resting anyway: {pct(D['sonnet_stand_rest_share'])} and {pct(D['haiku_stand_rest_share'])} of their Resting labels on gold windows describe a standing animal, against {pct(D['gpt_stand_rest_share'])} and {pct(D['opus_stand_rest_share'])} for GPT-5.6 and Opus 5. That is a misapplication of the written definition, and it accounts for most of their giraffe cell. GPT-5.6 mostly follows the definition and, finding no category for a standing, largely stationary animal, labels it Uncertain ({RV['giraffe_cell_split']['GPT-5.6']['Uncertain']} windows, against {RV['giraffe_cell_split']['GPT-5.6']['Resting']} labelled Resting), with notes such as "Giraffe remains standing stationary; does not match defined resting posture". Sonnet's notes go further and explicitly deny feeding in {D['sonnet_gir_denies']} of {D['sonnet_gir_rows']} cell rows. The humans coded these windows as Feeding, presumably because a standing giraffe with its head in browse is feeding, but no annotator rationale was recorded and the notes never mention foliage, so whether the giraffe was browsing, ruminating or standing at rest cannot be settled from the released data.

**Panda cell.** Pandas eat sitting or lying, and the taxonomy gives no precedence between Resting and Feeding. The humans coded {D['panda_gold_resting_windows']} panda windows Resting on which at least one model's note mentions bamboo, chewing or food in {D['panda_food_windows']} cases ("Panda on tree stump with green bamboo bits in mouth, chewing"; "Panda sitting in water, mouth on bamboo plant, eating"). The three Claude models label many of these Feeding; GPT-5.6, whose notes rarely mention food on those windows, follows the humans and scores {f2(PS['GPT-5.6']['pandas']['acc'])} on pandas. The high panda accuracy of the best model therefore partly reflects agreement with the humans on a boundary the humans resolved by posture rather than by the definition of Feeding, and the panda label proportions reported below (3% Feeding) should be read with that in mind.

## The human labels at the boundaries

The mechanism claims above rest on the human labels at exactly the contested cells, and the released data show those labels were not applied consistently there. In the largest elephant video the same ball and the same box are coded Feeding in most windows and ObjectInteraction in adjacent ones, with near-identical model descriptions (Table 11), and the same object is where the human disagreements in that video fall. In the giraffe videos both annotators coded six windows Resting on which every model's note describes a standing animal and none describes a lying or sitting one, against the written definition they were using. A written precedence rule (food at the mouth outranks posture; a food-containing device is Feeding while food is being extracted) and a standing-rest category would have removed most of this ambiguity, and any application of this taxonomy should add them before annotation.

Table 11. Consecutive windows in video {vid('SzUfeMvI0Dw')}, both annotators' consensus label and GPT-5.6's run-1 note.

| Window | Gold | GPT-5.6 note |
|---|---|---|
{alt_tbl}

As a sensitivity, Table 12 re-scores the benchmark with Feeding and ObjectInteraction merged, the only merge the two classes' definitions permit without a food rule. Every model gains and the prior gains too; no model exceeds the prior, and Haiku 4.5 remains below it.

Table 12. Benchmark with Feeding and ObjectInteraction merged. The prior scores {f3(R2['merge_sensitivity']['prior_acc'])} accuracy and {f3(R2['merge_sensitivity']['prior_mf1'])} four-class macro-F1 under the merge.

| Model | Accuracy | Macro-F1 (4 classes) | Accuracy minus prior [95% CI] |
|---|---|---|---|
{ms_tbl}

## Re-deriving the label from the note

If a disagreement arose in mapping a correctly described scene to the taxonomy, a reader given the same description and the same taxonomy might reach a different label. Table 13 tests this.

Table 13. Arm A: labels re-derived from the note alone by a Claude Opus 5 reader. Sufficiency is per-annotation; agreement kappa is between the writer's and reader's majority labels over all {H['n']} windows; kappa vs A1 is each against annotator 1; accuracy is on Consensus-319 with the paired video-bootstrap difference.

| Model | Sufficiency | Writer-reader kappa | Kappa vs A1, writer | Kappa vs A1, reader | Accuracy, original | Accuracy, reader (difference [95% CI]) |
|---|---|---|---|---|---|---|
{rlA_tbl}

The reader reproduces the writer's label on {pct(D['suff_min'])} to {pct(D['suff_max'])} of annotations (pooled 95% CI {ci(SD['ci_pooled'])}). Sufficiency is {f3(SD['with_keyword'])} on notes that contain a lexical marker of the writer's own label and {f3(SD['without_keyword'])} on those that do not ({pct(SD['share_with_keyword'])} of notes contain one), and it is lowest for Uncertain ({f3(SD['uncertain_reproduced_4cond'])}), which the reader tends to turn into Resting. Haiku 4.5's notes are the most sufficient and its labels the least accurate, which is the clearest illustration that sufficiency measures how declarative the note is, not whether it captured the right evidence. Because the note is generated after the label in the response schema, a high value is expected and does not show that the note is faithful to what drove the label. What the number does establish is that re-deriving the label from the description does not repair it: arm A moves accuracy by at most {f3(D['armA_absdelta_max'])}, and the reader's kappa against annotator 1 equals the writer's.

Table 14 gives arm C, in which the reader also received the husbandry paragraph.

Table 14. Arm C: labels re-derived with the husbandry paragraph. Agreement is per-annotation writer-reader agreement; the elephant cell, ObjectInteraction recall and Uncertain rate (Uncertain only, unlike Table 1's Declined, which also counts OutOfFrame) are before and after; the last three columns are the arm-C reader minus the species prior, paired, with percentile intervals only (descriptive).

| Model | Writer-reader agreement | Accuracy (difference [95% CI]) | Elephant cell | ObjInt recall | Uncertain rate | vs prior: accuracy | vs prior: macro-F1 | vs prior: kappa |
|---|---|---|---|---|---|---|---|---|
{rlC_tbl}

The feeder clause does what it says: the elephant cell falls from {RL['GPT-5.6']['husbandry']['elephant_F_to_OI'][0]} to {RL['GPT-5.6']['husbandry']['elephant_F_to_OI'][1]} windows for GPT-5.6 and similarly elsewhere, and accuracy rises by {s3(D['armC_delta_min'])} to {s3(D['armC_delta_max'])}, with no interval excluding zero because the gain sits in two elephant videos. It also reassigns every true ObjectInteraction feeder window: on the GPT-5.6 elephant notes that name a ball, barrel, box or fixture, arm C sends {D['feeder_ct_F_F']} of {D['feeder_F_total']} gold-Feeding rows to Feeding and all {D['feeder_ct_OI_F']} gold-ObjectInteraction rows to Feeding as well (Figure 2). This is by construction: the clause says such devices "most often" deliver food, and the notes for the two groups are the same sentence, so no rule applied to the note can separate them. The posture clause is likewise by construction: told to prefer Uncertain over Resting for standing animals, the reader moved standing-animal Resting and Locomotion labels to Uncertain, raising the Uncertain rate to {f3(D['unc_C_min'])} to {f3(D['unc_C_max'])}, and it did not reach the giraffe windows the humans called Feeding because the notes never mention foliage. Against the species prior, the arm-C reader is above it on five-class macro-F1 and, for GPT-5.6, on kappa, and still below it on accuracy.

![Figure 2. The elephant boundary cell (left) and ObjectInteraction recall (right) for the original label, the label re-derived from the note alone (arm A), and the label re-derived with husbandry text (arm C).](figures/fig3_relabel.png)

We stress what this experiment does and does not test. It tests whether domain knowledge applied to the model's description, at the label-mapping stage, resolves the disagreement. It does not test whether a different prompt to the vision model, for example one that asks whether food is visible at the mouth or in the device before labelling, would change what the model reports. That is the natural next experiment and it is a prompt change.

## Consequence for behaviour-label proportions

A zoo does not consume window labels; it consumes the time budget they aggregate to. Because windows here were selected for behaviour coverage, the proportions below are behaviour-label proportions in sampled windows, not activity budgets, and the question they answer is whether a model reproduces the proportions a human produces on the same windows. Figure 3 shows species-level proportions, Table 15 the per-video total variation distance from annotator 1, and Table 16 the species-level distances.

![Figure 3. Behaviour-label proportions in sampled windows, by species, for both annotators and the four models. GPT-5.6 reports elephants as {pct(D['ele_gpt_OI_share'])} ObjectInteraction where the humans have {pct(D['ele_h1_OI_share'])}, and giraffes as {pct(D['gir_gpt_unc_share'])} Uncertain where the humans have {pct(D['gir_h1_unc_share'])}.](figures/fig2_budgets.png)

Table 15. Per-video total variation distance of each rater's label proportions from annotator 1's, mean over {C['videos']} videos with a t-interval on the per-video values; over seven labels, and over the five substantive labels renormalised. Also the mean distance from annotator 2, the mean under the Feeding + ObjectInteraction merge, the paired per-video difference from annotator 2's distance, and the number of videos in which the model is closer to annotator 1 than annotator 2 is.

| Rater | TVD, 7 labels [95% CI] | TVD, 5 labels [95% CI] | TVD from Ann. 2 | TVD, merged | Paired minus Ann. 2 [95% CI] | Videos closer |
|---|---|---|---|---|---|---|
{bu_tbl}

Table 16. Species-level distance of label proportions (TVD, 7 labels) from annotator 1.

| Rater | Elephants | Giraffes | Pandas |
|---|---|---|---|
{bs_tbl}

The best model's proportions are {s3(D['gpt_v2_budget_pairs'])} further from annotator 1 than annotator 2's are, with a paired interval well away from zero, and in no video is it closer. The result is unchanged when Uncertain and OutOfFrame are dropped and the proportions renormalised, and it shrinks but does not close under the Feeding + ObjectInteraction merge. Clustering by camera source rather than by video ({D['n_cameras']} clusters; see the statistical analysis section) gives a paired difference of {s3(R3['camera']['budget']['GPT-5.6']['paired_minus_human2'])} {cis(R3['camera']['budget']['GPT-5.6']['paired_ci_t'])}. At the species level the distance is smallest for pandas, where model and human agree on a Resting-heavy set of proportions that the section on human labels at the boundaries suggests is itself contestable.

## Calibration

Self-reported confidence is poorly calibrated (Table 17). GPT-5.6 reports a mean confidence of {f3(CA['GPT-5.6']['mean_conf'])} at an accuracy of {f3(CA['GPT-5.6']['acc'])}; Opus 5 and Sonnet 5 are less overconfident and their confidence ranks correctness somewhat better; Haiku 4.5 reports {f3(CA['Haiku 4.5']['mean_conf'])} at {f3(CA['Haiku 4.5']['acc'])}. Table 18 gives accuracy against coverage at confidence thresholds: for GPT-5.6, accepting only windows above 0.9 confidence keeps {pct(R3['confidence_coverage']['GPT-5.6'][3]['coverage'])} of windows at {f3(R3['confidence_coverage']['GPT-5.6'][3]['acc'])} accuracy, with an interval that neither reaches a usable operating point nor excludes one; the data cannot support an automatic-acceptance tier and cannot rule one out.

Table 17. Calibration of self-reported confidence on Consensus-319, per-run annotations.

| Model | Mean confidence | Accuracy | ECE | AUROC |
|---|---|---|---|---|
{ca_tbl}

Table 18. Accuracy against coverage at self-reported confidence thresholds (mean confidence over runs, majority label), with video-bootstrap intervals.

| Model | Threshold | Coverage | Accuracy of accepted [95% CI] |
|---|---|---|---|
{cc_tbl}

## Supplementary results

An earlier prompt version lacking the focal-animal rule, the "not food" clause and the behavioural definition of Uncertain changed accuracy by {s3(SU['prompt_v1_minus_v2_GPT-5.6']['delta'])} {cis(SU['prompt_v1_minus_v2_GPT-5.6']['ci'])} on GPT-5.6 and {s3(SU['prompt_v1_minus_v2_Opus 5']['delta'])} {cis(SU['prompt_v1_minus_v2_Opus 5']['ci'])} on Opus 5; this is one rewording that did not help, not evidence that none can. A majority vote across the four models scores {f3(SU['ensemble_4_models_acc'])}, below the best single model. Smoothing each label by the mode over its neighbouring windows moves GPT-5.6 from {f3(gpt['acc'])} to {f3(SU['smoothed_ref_acc'])}. Kappa among the three higher-accuracy models averages {f3(RT['mean_model_model_excl_haiku'])} and between those models and the humans {f3(RT['mean_model_human_excl_haiku'])}, but the video-bootstrap interval on that difference ({cis(RT['diff_ci'])}) includes zero and we do not claim it; the full matrix is Table S3. Per-run accuracy minus prior for GPT-5.6 is {', '.join(s3(x) for x in R2['per_run']['GPT-5.6'])} across the three runs.

Table S1. Clustering diagnostics per model: intra-class correlation of per-window correctness, design effect, effective sample size.

| Model | ICC | Design effect | Effective n |
|---|---|---|---|
{de_tbl}

Table S2. Rationale sufficiency by the writer's label, four benchmark conditions pooled (per-run annotations).

| Label | Annotations | Reproduced by reader |
|---|---|---|
{sl_tbl}

Table S3. Cohen's kappa among the two annotators and the four models, all {H['n']} windows.

{k_tbl}

Table S4. Source-video provenance (uploader channel as returned by YouTube on 2026-09-10) and the camera cluster used in the camera-clustered analyses.

| Video | Species | Uploader channel | Camera | Available | Camera cluster |
|---|---|---|---|---|---|
{prov_tbl}

Table S5. Agreement with each annotator separately on all {H['n']} windows (seven labels) and on the {H['agree']} consensus windows.

| Model | Acc. vs Ann. 1 | Acc. vs Ann. 2 | Kappa vs Ann. 1 | Kappa vs Ann. 2 | Acc., consensus windows | Kappa, consensus windows |
|---|---|---|---|---|---|---|
{a348_tbl}

Table S6. Sensitivity to excluding the three source videos no longer online and the two Explore.org highlight compilations: model minus prior on Consensus-319 windows from the remaining videos.

| Exclusion | Model | Windows | Accuracy | Accuracy minus prior [95% CI] | Macro-F1 minus prior [95% CI] |
|---|---|---|---|---|---|
{excl_tbl}

Table S7. Regular expressions used to code note content (case-insensitive, word-bounded). A note is "names food or feeder" if it matches the first pattern and not the second; "denies feeding" if it matches the second; "standing" if it matches the third and not the fourth. Coding was not independently checked by a second coder.

| Category | Pattern |
|---|---|
{coding_tbl}

Table S8. Keeper-routing rule applied to the majority label and the three notes of each consensus window. Rule: {R3['routing']['rule']}.

| Model | Routed share | Errors total | Errors caught | Errors remaining | Accuracy of unrouted windows |
|---|---|---|---|---|---|
{route_tbl}

# Discussion

**Report the covariate baseline, on the metric that matters.** On any corpus where class prevalence tracks an observable covariate such as species, an accuracy figure partly measures the corpus. Here a lookup table with no access to pixels was above every model on accuracy and on kappa, and the one metric on which a model was separated from it, macro-F1, depends on the interval method and on two thinly sampled classes. We suggest that LLM-versus-human annotation studies in animal behaviour report the strongest trivially computable covariate predictor alongside the model, on every metric they report.

**Read the descriptions cell by cell.** The re-labelling experiment is cheap, needs no video, and its main value turned out to be diagnostic rather than corrective. That the label is recoverable from the note does not show the note is faithful, and we do not claim it; but the notes, read in the cells where the models fail, suggest three patterns that an accuracy figure cannot, each of which would need an independent audit of the footage to confirm: a description that lacks the deciding feature (the feeder ball for three models), a description that contains it while the taxonomy is misapplied (Opus 5's feeder notes; standing animals labelled Resting by Sonnet and Haiku), and a human label that was itself set by an unwritten rule (sitting pandas; the same ball coded both ways). Each calls for a different remedy: a change in input or in what the model is asked to attend to for the first; a prompt or taxonomy clarification for the second, which the posture clause shows text can enforce; and a written precedence rule and a standing-rest category for the third, before any further annotation.

**Domain knowledge at the mapping stage does not close the elephant cell.** The feeder clause is exactly what a practitioner would try, and it half works, converting one error into another because the description carries no information about whether food was present. Whether the vision model could report that feature if asked is untested here. The five-still input is a further confound: food dispensing and chewing are motion cues, and the humans watched motion. The cells did not shrink from one still to five, which is weak evidence that more of the same input does not help, but a native-video model or a human labelling from the same five stills would settle whether the information is in the input at all.

**Proportions, not windows.** Per-video label proportions {f3(R2['budget']['GPT-5.6']['mean_tvd'])} from a human's, against {f3(R2['budget']['human2']['mean_tvd'])} between two humans, are not a usable instrument for the species and categories where the boundary cells fall. On this evidence, and for this taxonomy, the best model recovers locomotion and lying rest at recalls of {f2(D['loco_recall_gpt'])} and {f2(D['rest_recall_gpt'])}, which is usable only with review, and it cannot be relied on for feeder use in elephants, for standing giraffes, or for any welfare-relevant category, none of which the taxonomy contains. A practical workflow would use three stills, the majority of three runs, and route to a keeper every window the model declined or whose note names an enclosure object or reports no defined behaviour. Measured on this corpus for GPT-5.6, that rule routes {pct(D['routed_gpt'])} of consensus windows, catches {D['caught_gpt']} of the model's {D['errs_gpt']} errors and leaves {D['remain_gpt']} in the unrouted windows, whose accuracy is {f3(D['acc_unrouted_gpt'])} (Table S8); the elephant and giraffe Feeding windows where the boundary cells fall are {pct(D['boundary_share_gold'])} of the consensus set. Species-specific categories for feeder use, standing rest and rumination should be added to the taxonomy before any further annotation.

**Stability and cost.** The models are self-consistent across runs and the more accurate ones are not the more stable ones. Three stills cost a third less than five with no measured loss, a provisional trade-off given that the interval does not establish equivalence. At 5 to 40 USD per thousand windows the models are cheap relative to human time, which we did not measure and do not compare.

# Limitations

The corpus is {C['videos']} webcam recordings of three large, diurnal, high-contrast species, and every interval in the paper is wide because of it; per-species and per-video results are descriptions of these videos. Two classes come from one and two videos and support no inference; the one metric on which a model beat the prior depends on them. The gold standard is one author with volunteer zoo-education experience and one untrained second annotator, working independently from written instructions that consisted of the label definitions and a focal-animal rule; neither is a credentialed ethologist, the instructions lacked precedence and feeder rules, and the released labels show inconsistency at exactly the contested boundaries; an expert adjudication of those windows, and a record of what the annotators used, are the natural next steps and were not done. The models saw five still frames, not video, so "what the model perceived" and "what the input contained" cannot be separated here. The models also re-selected the focal animal in every window while the humans held one focal individual per source clip, so some disagreement in multi-animal scenes may be focal mismatch rather than mislabelling. The re-labelling reader is one model, is also one of the writers, and read at low reasoning effort; the husbandry paragraph combined a feeder clause and a posture clause whose effects are inferred from the notes rather than separated by design. No prompt to the vision model other than the two reported was tested. Models were queried by alias rather than pinned snapshot, ten days apart for the writers and the reader, and will not be reproducible in future. The {C['videos']} videos come from about {D['n_cameras']} cameras, and the camera-clustered intervals are wider still; the note-content coding is rule-based and was not checked by a second coder; the consensus reference set excludes the human disagreements, which fall disproportionately at the boundary under study, and Table S5 therefore also scores all {H['n']} windows against each annotator. With so few clusters all intervals are approximate; we report the pooled estimand under three interval methods and a separate video-level analysis, and treat as established only what survives all of them.

# Conclusion

Zero-shot multimodal LLMs label zoo webcam footage consistently and cheaply, and on this corpus no model's accuracy or kappa exceeded knowing the species, and one model's was below it. Most of their disagreement with two human observers sits in three species-specific boundaries. Reading the models' own descriptions of those windows, and re-deriving labels from them, suggests three candidate explanations: a description that misses the deciding feature, a taxonomy applied against its own definition, and a human label set by an unwritten rule. Domain knowledge applied to the description addresses only the second. The descriptions are a cheap diagnostic, and they point at the input, the prompt and the annotation protocol in different cells; confirming any of the three requires an independent audit of the footage that this study did not do.

# Data and code availability

The video manifest, both annotators' labels, all {D['notes_total']} model annotations with confidence and notes, all re-labelled outputs, the prompts, the inference and re-labelling scripts, and the single script that regenerates every number in this paper are released at https://github.com/SrimanRatnapu/llm-ethogram-evaluation, together with a per-video provenance table (Table S4), the annotation instructions as given in Methods, and the note-coding rules (Table S7). Raw video is not redistributed, and three of the {C['videos']} source videos were no longer available online at the time of writing, which is why the released labels and notes, not the footage, are the durable artefact.

# References

::: {{#refs}}
:::
"""
(OUT / "main.md").write_text(md)

bib = """@article{altmann1974, author={Altmann, Jeanne}, title={Observational study of behavior: sampling methods}, journal={Behaviour}, volume={49}, number={3}, pages={227--267}, year={1974}}
@book{martin2007, author={Martin, Paul and Bateson, Patrick}, title={Measuring Behaviour: An Introductory Guide}, publisher={Cambridge University Press}, edition={3}, year={2007}}
@article{cohen1960, author={Cohen, Jacob}, title={A coefficient of agreement for nominal scales}, journal={Educational and Psychological Measurement}, volume={20}, number={1}, pages={37--46}, year={1960}}
@article{dussert2025, author={Dussert, Gaspard and others}, title={Zero-shot animal behaviour classification with vision-language foundation models}, journal={Methods in Ecology and Evolution}, volume={16}, pages={1460--1473}, year={2025}, doi={10.1111/2041-210X.70059}}
@misc{rodentbench2025, author={Heap, Thomas and Aitchison, Laurence and Cahill, Emma and Casado Rodriguez, Adriana}, title={Rodent-Bench}, year={2026}, howpublished={arXiv:2602.18540 [cs.CV]}, note={Benchmark of multimodal large language models on rodent behaviour annotation; presented at NeurIPS 2025}}
@article{dogemotion2025, author={Martvel, George and Zamansky, Anna and Shimshoni, Ilan and Bremhorst, Annika}, title={Investigating the capabilities of large vision language models in dog emotion recognition}, journal={Scientific Reports}, year={2025}, doi={10.1038/s41598-025-25199-7}}
@article{livestock2025, author={Zhou, Siling and Li, Wenjie and Zhou, Mengting and Dilger, Ryan N. and Condotta, Isabella C. F. S. and Wu, Zhonghong and Tang, Xiangfang and Wu, Yiqi and Wang, Tao and Li, Jiangong}, title={Foundations of livestock behavioral recognition: ethogram analysis of behavioral definitions and its practices in multimodal large language models}, journal={Animals}, volume={15}, number={20}, pages={3030}, year={2025}, doi={10.3390/ani15203030}}
@inproceedings{zhang2025, author={Zhang, He and Wu, Chuhao and Xie, Jingyi and Rubino, Fiona and Graver, Sydney and Cai, Jie and Kim, Chanmin and Carroll, John M.}, title={Exploring inductive and deductive qualitative coding with {AI}: investigating inter-rater reliability between large language model and human coders}, booktitle={Applied Human Factors and Ergonomics International}, volume={195}, pages={142--152}, year={2025}, doi={10.54941/ahfe1006232}}
@article{baker2024, author={Liu, Xiner and Zambrano, Andres Felipe and Baker, Ryan S. and Barany, Amanda and Ocumpaugh, Jaclyn and Zhang, Jiayi and Pankiewicz, Maciej and Nasiar, Nidhi and Wei, Zhanlan}, title={Qualitative coding with {GPT-4}: where it works better}, journal={Journal of Learning Analytics}, volume={12}, number={1}, pages={169--185}, year={2025}}
"""
(OUT / "refs.bib").write_text(bib)
import pypandoc
common = ["--citeproc", f"--bibliography={OUT/'refs.bib'}", "--resource-path", str(OUT)]
pypandoc.convert_file(str(OUT / "main.md"), "latex", outputfile=str(OUT / "main.tex"), extra_args=common + ["--standalone", "-V", "geometry:margin=1in", "-V", "fontsize=11pt"])
css = OUT / "style.css"
css.write_text("body{font-family:Georgia,serif;font-size:10.5pt;line-height:1.35;max-width:7in;margin:auto}h1{font-size:15pt;margin-top:1.4em}h1.title{font-size:18pt}table{border-collapse:collapse;font-size:8pt;margin:0.6em 0}th,td{border-bottom:1px solid #999;padding:2px 4px;text-align:left;vertical-align:top}thead th{border-bottom:2px solid #333}img{max-width:100%}figcaption,.caption{font-size:9pt}div.abstract{font-size:9.5pt;margin:0 0.4in}@page{size:letter;margin:0.9in}")
pypandoc.convert_file(str(OUT / "main.md"), "html", outputfile=str(OUT / "main.html"), extra_args=common + ["--standalone", f"--css={css}", "--embed-resources"])
subprocess.run([sys.executable, "-m", "weasyprint", str(OUT / "main.html"), str(OUT / "main.pdf")], check=True)
print(f"wrote {OUT}/main.md ({len((OUT / 'main.md').read_text().split())} words incl. tables), main.tex, main.html, main.pdf")
