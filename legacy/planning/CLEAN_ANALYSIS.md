# Clean analysis and levels

A from-scratch pass over everything that exists, with earlier framings set aside. Every number
here is produced by one script, `analysis/clean_analysis.py`, into `data/clean_analysis.json`.
No new data was generated. Intervals are 3,000-replicate percentile bootstraps over the 14
source videos; model comparisons are paired on identical windows.

---

## 1. Design decisions

What is kept:

| Asset | Use |
|---|---|
| Both human annotators, 348 windows | Reliability; Gold-319 (both agree, label not OutOfFrame/Uncertain) is the only evaluation set |
| GPT-5.6, Opus 5, Sonnet 5, Haiku 4.5 at 5 frames, prompt v2, 3 runs each | The benchmark. Label per window is the majority of 3 runs |
| GPT-5.6 at 1 and 3 frames, prompt v2 | The one ablation |
| Notes from the four benchmark conditions | Mechanism evidence |
| Notes-only relabel, arms A (blind) and C (husbandry) | The one intervention |

What is discarded, and why:

- **Prompt v1 conditions.** v1 differs from v2 in three things at once (focal-animal rule, the
  "not food" clause, the Uncertain definition), so it cannot attribute an effect. Its within-model
  deltas are -0.028 [-0.074, +0.011] and 0.000 [-0.023, +0.027]; one sentence in the supplement.
- **Relabel arm B (species).** Identical to arm A to two decimals in every condition.
- **Confidence triage.** Confidence is weakly informative and the operating points never reach a
  usable accuracy; calibration is kept as one small table instead.
- **Cross-model ensembles and neighbour-window smoothing.** Both are null (ensemble of four
  0.580 versus best single 0.639; smoothing 0.639 to 0.646). One sentence in the supplement.
- **Consensus-333 seven-label scoring.** Adds a second evaluation set for a small gain in
  completeness; dropped for simplicity.
- **Per-class claims for Social (1 video) and ObjectInteraction (2 videos).** Rows shown, no claims.
- **Any window-level interval.** The design effect is about 7.6; effective n is about 42.

---

## 2. Results, in the order a paper would present them

### 2.1 Corpus and human reliability

348 windows, 14 videos, three species. Humans agree on 333 windows; kappa 0.937 [0.882, 0.976].
Class prevalence tracks species: elephants 60% Feeding, giraffes 77% Feeding, pandas 75% Resting.
Gold-319 has Feeding from 10 videos, Locomotion 9, Resting 9, ObjectInteraction 2, Social 1.

### 2.2 Benchmark

| Model | Accuracy [CI] | Run SD | Macro-F1 [CI] | Kappa | Uncertain | Stable | USD / 1,000 windows |
|---|---|---|---|---|---|---|---|
| GPT-5.6 | 0.639 [0.478, 0.781] | 0.014 | 0.653 [0.409, 0.765] | 0.530 | 0.075 | 0.81 | 9.27 |
| Opus 5 | 0.561 [0.405, 0.727] | 0.008 | 0.561 [0.318, 0.626] | 0.408 | 0.034 | 0.92 | 39.93 |
| Sonnet 5 | 0.545 [0.401, 0.697] | 0.002 | 0.582 [0.319, 0.672] | 0.382 | 0.016 | 0.95 | 23.44 |
| Haiku 4.5 | 0.295 [0.177, 0.432] | 0.008 | 0.341 [0.155, 0.414] | 0.078 | 0.000 | 0.84 | 6.63 |

Marginal intervals overlap everywhere and cannot rank models. Paired against GPT-5.6, Holm over
three: Haiku -0.345 [-0.519, -0.174] (Holm p 0.001); Sonnet -0.094 [-0.175, -0.015] (Holm p
0.049); Opus -0.078 [-0.186, +0.017] (p 0.12). Run-to-run kappa 0.84 to 0.96, so the label is
stable within a model.

Baselines: constant Feeding 0.486 accuracy; per-species prior (leave-one-video-out) 0.752
accuracy, 0.336 macro-F1, 0.570 kappa. Paired against the prior:

| Model | Accuracy minus prior | Macro-F1 minus prior |
|---|---|---|
| GPT-5.6 | -0.113 [-0.295, +0.091] | +0.317 [+0.073, +0.448], p 0.0003 |
| Opus 5 | -0.191 [-0.356, -0.013] | +0.225 [-0.023, +0.297] |
| Sonnet 5 | -0.207 [-0.373, -0.019] | +0.246 [-0.014, +0.344] |
| Haiku 4.5 | -0.458 [-0.658, -0.228] | +0.005 [-0.205, +0.110] |

Only GPT-5.6 shows a macro-F1 advantage over the prior that survives clustering. Opus and
Sonnet are below the prior on accuracy and not distinguishable from it on macro-F1. This is a
narrower claim than "models beat the prior on macro-F1" and it is the one the data supports.

### 2.3 Frame ablation (GPT-5.6)

One frame is worse than five: -0.113 [-0.187, -0.042]. Three frames are indistinguishable
from five: -0.009 [-0.057, +0.033] at 31% lower cost. Temporal context helps and saturates.

### 2.4 Where the disagreement is

Per species (GPT-5.6): pandas 0.84 [0.75, 0.93], giraffes 0.56 [0.29, 0.79], elephants 0.51
[0.25, 0.78]. The same ordering holds for Opus and Sonnet. Two elephant videos sit at 0.16 to
0.21 for every model; two giraffe videos at 0.16 to 0.41.

Two cells hold most of the errors:

| Model | Total errors | Elephant Feeding read as ObjectInteraction (of 78) | Giraffe Feeding read as Uncertain or Resting (of 73) | Share of all errors |
|---|---|---|---|---|
| GPT-5.6 | 115 | 43 | 25 | 0.59 |
| Opus 5 | 140 | 36 | 9 | 0.32 |
| Sonnet 5 | 145 | 41 | 31 | 0.50 |
| Haiku 4.5 | 225 | 33 | 43 | 0.34 |

The notes say what the models see. On the elephant cell: "repeatedly manipulates the large
ball with its trunk." On the giraffe cell: "remains standing stationary; does not match defined
resting posture." The first is a feeder ball, the second is a browsing giraffe. In both cases the
model reports a scene that is compatible with the human label but does not contain the
feature the humans used.

### 2.5 The intervention: relabel from the note alone

An Opus 5 reader that sees only the taxonomy and the note, never the frames.

| Model | Note reproduces the label (arm A) | Writer-reader kappa, 348 windows | Accuracy, arm A | Accuracy, arm C | Elephant cell, C | ObjectInteraction recall, C |
|---|---|---|---|---|---|---|
| GPT-5.6 | 0.967 | 0.953 | 0.639 (0.000) | 0.730 [-0.016, +0.224] | 43 to 5 | 0.93 to 0.50 |
| Opus 5 | 0.946 | 0.937 | 0.571 (+0.009) | 0.627 [-0.006, +0.162] | 36 to 9 | 0.43 to 0.07 |
| Sonnet 5 | 0.944 | 0.956 | 0.542 (-0.003) | 0.589 [-0.042, +0.143] | 41 to 16 | 0.71 to 0.50 |
| Haiku 4.5 | 0.980 | 0.977 | 0.295 (0.000) | 0.342 [-0.034, +0.143] | 33 to 21 | 0.29 to 0.14 |

Three things follow. The label is determined by the note: writer-reader kappa from a 12-word
sentence equals or exceeds human-human kappa from the video. Re-deciding the label from the
same note changes nothing (arm A). Telling the reader that balls and barrels are feeders (arm C)
empties the elephant cell, but on the reference condition it sends 154 of 155 gold-Feeding
feeder-ball rows to Feeding and all 19 gold-ObjectInteraction feeder-ball rows to Feeding as
well, because the notes are the same sentence. No arm-C accuracy interval excludes zero, no
arm-C accuracy exceeds the species prior, and ObjectInteraction recall halves. Arm C's
standing-posture clause also moved 423 Resting and 122 Locomotion rows to Uncertain, which is
why Uncertain rises to 0.09 to 0.17; the humans coded standing giraffes as Feeding, not
Uncertain, and the notes never mention foliage or a feeder, so no text rule can reach them.

### 2.6 Use-case consequence: activity budgets

Per-video total variation distance of each rater's behaviour budget from annotator 1:

| Rater | Mean TVD [CI] | Median | Max |
|---|---|---|---|
| Annotator 2 | 0.029 [0.012, 0.042] | 0.014 | 0.167 |
| GPT-5.6 | 0.298 [0.194, 0.392] | 0.271 | 0.833 |
| Opus 5 | 0.376 [0.281, 0.469] | 0.438 | 0.722 |
| Sonnet 5 | 0.378 [0.292, 0.465] | 0.396 | 0.750 |
| Haiku 4.5 | 0.644 [0.536, 0.756] | 0.674 | 1.000 |

This is the cleanest separation in the data set: the human interval and every model interval
are disjoint. At the species level GPT-5.6 reports elephants as 48% ObjectInteraction where
the humans have 12%, and giraffes as 30% Uncertain where the humans have 5%.

### 2.7 Calibration

GPT-5.6 reports mean confidence 0.89 at accuracy 0.63 (ECE 0.26, AUROC 0.67). Opus and Sonnet
report 0.72 to 0.74 at 0.55 to 0.56 (ECE 0.17 to 0.19, AUROC 0.71 to 0.74). Haiku's confidence is
uninformative (AUROC 0.57).

### 2.8 Rater structure, descriptive only

Kappa among GPT-5.6, Opus 5 and Sonnet 5 averages 0.574; between those models and the humans
0.441; between the humans 0.937. The clustered interval on the model-model minus model-human
difference is [-0.036, +0.304], so with 14 videos this cannot be stated as a finding. It is
reported as a matrix and read alongside 2.4 and 2.5, which carry the actual evidence that the
disagreement is systematic.

---

## 3. What the data supports as the paper's claims

1. On a small clustered zoo-camera corpus, zero-shot multimodal models label 10-second windows
   with accuracy 0.30 to 0.64 against a human standard of kappa 0.94, with stable labels
   across runs and a saturating benefit from frames.
2. Accuracy does not separate any model from a per-species lookup table; only GPT-5.6 is
   separated from it on macro-F1.
3. Most disagreement sits in two species-specific cells, a feeder-device cell in elephants and
   a standing-posture cell in giraffes.
4. The label follows from what the model reports seeing (writer-reader kappa 0.94 to 0.98),
   and what it reports seeing does not contain the feature the humans used. Injecting that
   knowledge as text moves the boundary without separating the cases. The gap is in perception,
   not in the mapping from perception to taxonomy.
5. The practical consequence is a behaviour budget 0.30 away from the human budget, against
   0.03 between humans.

Claims the data does not support and the paper should not make: that models agree with each
other more than with humans (interval includes zero); any per-class claim for Social or
ObjectInteraction; any welfare inference; any claim about pinned model versions.

---

## 4. Levels

**Level 1, bare minimum (a methods note).** Sections 2.1, 2.2, 2.4 and limitations. Data used:
both humans, four models at 5 frames prompt v2, the reference model's notes for the two
verbatim quotations. Five tables (corpus, human reliability, benchmark, baselines with paired
deltas, boundary cells), one figure (per-video accuracy). Claims 1 to 3.

**Level 2, the recommended paper.** Level 1 plus 2.3, 2.5, 2.6, 2.7. Adds the frame ablation,
the relabel arms A and C, the activity-budget table, and calibration. Four more tables, two
more figures (budget bars per species; arm A versus arm C boundary counts). Claims 1 to 5. This
is the level where the paper has an intervention, a use-case metric, and a mechanism, which is
what the comparable accepted papers have.

**Level 3, the extended paper.** Level 2 plus 2.8 as a descriptive matrix, the per-video
accuracy matrix across models, and the supplement (prompt v1, ensembles, smoothing). Adds a
reader-as-rater column to the kappa matrix. Claims unchanged; the additions show the
robustness of claims 3 and 4 across conditions rather than adding new ones.

---

## 5. What else should be done

In priority order. The first two involve small amounts of new labelling on existing clips; the
rest need nothing new.

1. **Adjudicate the two boundary cells with a credentialed ethologist.** About 50 elephant
   feeder-ball windows and about 30 standing-giraffe windows, existing clips, no new video.
   The paper's mechanism claim rests on the human labels at exactly these boundaries; an
   expert confirming them (or not) is the single most valuable addition. Cost: a few hours of
   one person's time.
2. **Record what the annotators used.** A one-line rationale from each annotator on the same
   80 windows, so "the feature the humans used" can be named rather than inferred.
3. **More source videos, not more model runs.** The binding constraint on every interval is
   14 clusters. If any further data collection is ever done, it should be additional videos
   of the same three species, annotated by the same two people, not additional models,
   prompts, or frames.
4. **Optional, about 70 USD:** the two split husbandry arms (feeder clause alone, posture
   clause alone), already implemented as `husbandry_feeder` and `husbandry_posture`. Given
   that arm C's accuracy intervals all include zero, this is a refinement, not a requirement.
5. **Do not run:** more prompt versions, more frame densities, ensembles, smoothing, triage
   thresholds, or additional reader models. The existing results already show these do not
   move the boundary.
