---
title: "Supplementary Materials for: Zero-Shot Multimodal Language Models as Ethogram Annotators on Zoo Webcam Footage: Where They Disagree with Human Observers, and What Their Own Descriptions Reveal"
---

**Sriman Ratnapu** ^1,\*^

^1^ University of California, Santa Cruz, Santa Cruz, CA 95064, USA; \* Correspondence: sratnapu@ucsc.edu

These tables are referred to from the main text. Every value is regenerated from the released files by the analysis script at https://github.com/SrimanRatnapu/llm-ethogram-evaluation.

Table S1. Clustering diagnostics per model: intra-class correlation of per-window correctness, design effect, effective sample size.

| Model | ICC | Design effect | Effective n |
|---|---|---|---|
| GPT-5.6 | 0.326 | 8.10 | 39 |
| Claude Opus 5 | 0.366 | 8.97 | 36 |
| Claude Sonnet 5 | 0.300 | 7.53 | 42 |
| Claude Haiku 4.5 | 0.269 | 6.85 | 46 |

Table S2. Rationale sufficiency by the writer's label, four benchmark conditions pooled (per-run annotations).

| Label | Annotations | Reproduced by reader |
|---|---|---|
| Feeding | 1105 | 0.985 |
| Resting | 993 | 1.000 |
| Locomotion | 908 | 0.919 |
| ObjectInteraction | 788 | 0.948 |
| Social | 141 | 1.000 |
| OutOfFrame | 115 | 0.983 |
| Uncertain | 126 | 0.722 |

Table S3. Cohen's kappa among the two annotators and the four models, all 348 windows.

| | Ann. 1 | Ann. 2 | GPT-5.6 | Opus 5 | Sonnet 5 | Haiku 4.5 |
|---|---|---|---|---|---|---|
| Ann. 1 | 1.00 | 0.94 | 0.53 | 0.41 | 0.39 | 0.10 |
| Ann. 2 | 0.94 | 1.00 | 0.53 | 0.41 | 0.38 | 0.09 |
| GPT-5.6 | 0.53 | 0.53 | 1.00 | 0.57 | 0.55 | 0.24 |
| Opus 5 | 0.41 | 0.41 | 0.57 | 1.00 | 0.60 | 0.25 |
| Sonnet 5 | 0.39 | 0.38 | 0.55 | 0.60 | 1.00 | 0.39 |
| Haiku 4.5 | 0.10 | 0.09 | 0.24 | 0.25 | 0.39 | 1.00 |

Table S4. Source-video provenance (uploader channel as returned by YouTube on 2026-09-10) and the camera cluster used in the camera-clustered analyses.

| Video | Species | Uploader channel | Camera | Available | Camera cluster |
|---|---|---|---|---|---|
| V1 | elephants | San Diego Zoo Safari Park | institution-operated fixed webcam | yes | SDZSP-elephant-cam |
| V10 | pandas | Explore Live Nature Cams | Explore.org webcam highlights compilation | yes | Wolong-panda-cam |
| V11 | giraffes | Ozolio Live | institution webcam via webcam operator | yes | Houston-giraffes-cam |
| V12 | pandas | Explore Bears | Explore.org webcam highlights compilation | yes | Wolong-panda-cam |
| V13 | giraffes | unknown (video no longer available) | unknown | no | unknown-V13 |
| V14 | pandas | Explore Recorder 2017 - Q1 | Explore.org fixed webcam recording | yes | Wolong-panda-cam |
| V2 | pandas | Explore Recorder 2017 - Q1 | Explore.org fixed webcam recording | yes | Wolong-panda-cam |
| V3 | elephants | Ozolio Live | institution webcam via webcam operator | yes | Houston-elephants-cam |
| V4 | pandas | Explore Recorder 2017 - Q1 | Explore.org fixed webcam recording | yes | Wolong-panda-cam |
| V5 | elephants | San Diego Zoo Safari Park | institution-operated fixed webcam | yes | SDZSP-elephant-cam |
| V6 | elephants | Beaches Be Trippin | third-party re-upload of a zoo webcam | yes | thirdparty-V6 |
| V7 | giraffes | unknown (video no longer available) | unknown | no | unknown-V7 |
| V8 | elephants | San Diego Zoo Safari Park | institution-operated fixed webcam | yes | SDZSP-elephant-cam |
| V9 | giraffes | unknown (video no longer available) | unknown | no | unknown-V9 |

Table S5. Agreement with each annotator separately on all 348 windows (seven labels) and on the 333 consensus windows.

| Model | Acc. vs Ann. 1 | Acc. vs Ann. 2 | Kappa vs Ann. 1 | Kappa vs Ann. 2 | Acc., consensus windows | Kappa, consensus windows |
|---|---|---|---|---|---|---|
| GPT-5.6 | 0.629 | 0.626 | 0.530 | 0.528 | 0.646 | 0.547 |
| Claude Opus 5 | 0.555 | 0.549 | 0.413 | 0.408 | 0.568 | 0.428 |
| Claude Sonnet 5 | 0.537 | 0.532 | 0.388 | 0.382 | 0.553 | 0.403 |
| Claude Haiku 4.5 | 0.296 | 0.282 | 0.100 | 0.087 | 0.294 | 0.093 |

Table S6. Sensitivity to excluding the three source videos no longer online and the two Explore.org highlight compilations: model minus prior on Consensus-319 windows from the remaining videos.

| Exclusion | Model | Windows | Accuracy | Accuracy minus prior [95% CI] | Macro-F1 minus prior [95% CI] |
|---|---|---|---|---|---|
| without unavailable | GPT-5.6 | 252 | 0.635 | -0.075 [-0.292, +0.167] | +0.309 [+0.048, +0.474] |
| without unavailable | Claude Opus 5 | 252 | 0.552 | -0.159 [-0.347, +0.055] | +0.239 [-0.015, +0.323] |
| without unavailable | Claude Sonnet 5 | 252 | 0.532 | -0.179 [-0.372, +0.049] | +0.249 [-0.022, +0.366] |
| without unavailable | Claude Haiku 4.5 | 252 | 0.337 | -0.373 [-0.603, -0.132] | +0.042 [-0.188, +0.163] |
| without compilations | GPT-5.6 | 274 | 0.624 | -0.142 [-0.338, +0.090] | +0.314 [+0.065, +0.447] |
| without compilations | Claude Opus 5 | 274 | 0.569 | -0.197 [-0.375, +0.000] | +0.229 [-0.016, +0.304] |
| without compilations | Claude Sonnet 5 | 274 | 0.555 | -0.212 [-0.398, +0.008] | +0.254 [-0.011, +0.371] |
| without compilations | Claude Haiku 4.5 | 274 | 0.281 | -0.485 [-0.704, -0.237] | -0.008 [-0.217, +0.130] |
| without both | GPT-5.6 | 207 | 0.614 | -0.106 [-0.352, +0.191] | +0.303 [+0.031, +0.471] |
| without both | Claude Opus 5 | 207 | 0.560 | -0.159 [-0.373, +0.081] | +0.248 [-0.009, +0.329] |
| without both | Claude Sonnet 5 | 207 | 0.541 | -0.179 [-0.401, +0.095] | +0.260 [-0.020, +0.388] |
| without both | Claude Haiku 4.5 | 207 | 0.329 | -0.391 [-0.631, -0.119] | +0.030 [-0.199, +0.179] |

Table S7. Regular expressions used to code note content (case-insensitive, word-bounded). A note is "names food or feeder" if it matches the first pattern and not the second; "denies feeding" if it matches the second; "standing" if it matches the third and not the fourth. Coding was not independently checked by a second coder.

| Category | Pattern |
|---|---|
| food or feeder | `\b(?:hay|food|feed|feeder|feeding|eat|eating|chew|browse|leaves|foliage|bamboo|vegetation|forag|graz|mouth)\w*` |
| denies feeding | `\b(?:no|not|without|neither)\b[^.;]{0,25}\b(?:feed|eat|food|forag|chew)\w*` |
| standing | `\b(?:stand|standing|stands|stood|upright)\b` |
| lying or sitting excluded | `\b(?:lying|lies|lie|sitting|sits|seated|recumbent|prone|sprawl)\w*` |
| feeder like object | `\b(?:ball|barrel|box|fixture|hanging|feeder|net|rack)\b` |
| routing object | `\b(?:ball|barrel|box|fixture|object|log|toy|enrichment|rope|tire|feeder|net|rack|structure|railing|barrier|fence|wall)\w*` |
| routing no defined | `no (?:single|clear|defined)|does not match|no defined|uncertain|unclear` |

Table S8. Keeper-routing rule applied to the majority label and the three notes of each consensus window. Rule: route if majority label is Uncertain or OutOfFrame, or any of the three notes names an enclosure object (ball, barrel, box, fixture, object, log, toy, enrichment, rope, tire, feeder, net, rack, structure, railing, barrier, fence, wall), or any note reports no defined behaviour.

| Model | Routed share | Errors total | Errors caught | Errors remaining | Accuracy of unrouted windows |
|---|---|---|---|---|---|
| GPT-5.6 | 0.596 | 115 | 93 | 22 | 0.829 |
| Claude Opus 5 | 0.564 | 140 | 93 | 47 | 0.662 |
| Claude Sonnet 5 | 0.655 | 145 | 105 | 40 | 0.636 |
| Claude Haiku 4.5 | 0.313 | 225 | 74 | 151 | 0.311 |
