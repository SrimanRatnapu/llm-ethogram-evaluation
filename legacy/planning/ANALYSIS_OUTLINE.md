# Fresh analysis plan: reusing all existing labels, no new data

Status: **outline only**. Nothing here is written as paper text. Every number quoted below
is a preliminary point estimate computed by `analysis/explore_reframing.py` from the released
CSVs, with no confidence intervals yet. They are cited to show that a proposed section is
supported by the data, not as results to report.

---

## 0. What exists and what this plan changes

### Data inventory (fixed; nothing more will be generated)

| Asset | Size | Notes |
|---|---|---|
| Human labels, annotator 1 and 2 | 348 windows each | 7-label taxonomy; agreement 333/348, kappa 0.937 |
| Model labels | 8 conditions x 348 windows x 3 runs = 8,352 rows | label, confidence, free-text note, tokens, cost |
| Source structure | 14 videos, 3 species (5 elephant, 4 giraffe, 5 panda) | windows are consecutive 10 s clips |
| Prompts | v1, v2 | v2 adds a focal-animal rule, "not food" clause, and a behavioral definition of Uncertain |
| Conditions | GPT-5.6 at 1/3/5 frames (v2), GPT-5.6 5f (v1), Opus 5 5f (v1, v2), Sonnet 5 5f (v2), Haiku 4.5 5f (v2) | |

Derived sets used throughout:

- **Gold-319**: both annotators agree, label not OutOfFrame/Uncertain. Existing definition, keep.
- **Consensus-333**: both annotators agree, any label. New. Lets us score abstention.
- **Disagreement-15**: annotators differ. New. Used as a human-difficulty probe.

### What the existing paper argued

"Accuracy is confounded with corpus structure": a per-species lookup beats every model on
accuracy, one confusion cell (Feeding read as ObjectInteraction) dominates every model's errors,
and stating the rule in the prompt does not fix it. Plus a negative result on confidence triage.

### What the fresh framing argues instead

**Models do not disagree with humans noisily. They agree with each other, and with themselves
across runs, on a different ethogram.** The disagreement is systematic, scene-level, shared
across providers and tiers, faithful to the model's own stated perception, and therefore not
removable by any of the zero-data-cost levers a practitioner reaches for (more frames,
ensembling, temporal smoothing, prompt wording, confidence thresholds). What does move it is the
taxonomy boundary itself. The practical consequence is measured where a zoo would feel it: in the
activity budget.

This keeps every result from the existing paper as supporting evidence but reorganises the paper
around one mechanism with several independent lines of evidence, instead of around a critique of
a metric. The species-prior baseline becomes one exhibit rather than the headline.

Preliminary evidence that this thesis holds (all from existing data):

| Line of evidence | Preliminary number |
|---|---|
| Model-model agreement exceeds model-human agreement | kappa GPT-5.6 vs Opus 5 = 0.57, Opus vs Sonnet = 0.60; every model vs either human = 0.38 to 0.53 |
| Prompt and frame count barely move a model's ethogram | within-GPT kappa across prompts 0.81, across 5f/3f 0.77; within-Opus across prompts 0.84 |
| Unanimity across all 24 runs is not accuracy | 59 windows unanimous across 24 runs; only 54% correct; 24 of the 27 wrong are elephant Feeding, 24 of 27 in two videos |
| Same videos are hard for every model | Spearman correlation of per-video accuracy across the 8 conditions = 0.68 |
| Ensembling does not help | majority over 8 conditions 0.630, over all 24 runs 0.630, best single condition 0.639 |
| Temporal smoothing does not help | mode over +/-1 neighbour: 0.639 to 0.646 (GPT), 0.561 to 0.564 (Opus), 0.295 to 0.292 (Haiku) |
| Runs are self-consistent | mean pairwise run kappa 0.74 (GPT 1f) to 0.96 (Opus v1, Sonnet) |
| The stated rationale matches the wrong label | on gold-Feeding windows the model called ObjectInteraction, 83 to 95% of notes contain an object word and 0 to 28% a food word; on windows it called Feeding, 83 to 99% contain a food word |
| Merging the contested boundary recovers most of the gap | Feeding + ObjectInteraction merged: GPT 0.639 to 0.787, Opus 0.561 to 0.696, Sonnet 0.545 to 0.683 |
| Activity budgets diverge far more than annotators do | per-video total-variation distance to annotator 1: annotator 2 = 0.03; best model = 0.30; Haiku = 0.64 |

---

## 1. Research questions

- **RQ1 (benchmark).** How well do current multimodal LLMs reproduce a high-reliability human
  ethogram on zoo camera footage, once inference respects the video-clustered design, and how do
  model tier, frame density and prompt version rank?
- **RQ2 (nature of disagreement).** Is model-human disagreement noise or a systematic,
  shared, alternative labelling? Where is it located (species, scene, class boundary), and what
  does the model say it is seeing?
- **RQ3 (use-case consequence).** What does the disagreement do to the quantities a zoo
  actually uses, namely activity budgets and bout structure, and which zero-data-cost levers
  change it?

---

## 2. Analysis plan, section by section

Each block lists: question, method, primary metric, inference, outputs, and script status
(R = reuse existing code, N = new).

### 2.1 Corpus and human reliability (R, minor additions)

- Human-human kappa with video-clustered interval; per-class disagreement rates
  base-rate corrected (exists).
- **New:** Disagreement-15 characterised as a difficulty probe. Preliminary: pooled model error
  rate on those windows is 0.72 versus 0.46 elsewhere. Report as a table, one row per condition.
- **New:** Clustering diagnostics generalised to every condition, not only the reference:
  lag-1 same-label probability and number of label transitions per video for each human and
  each condition (preliminary: humans 73 and 81 transitions; models 73 to 157). This is the
  first exhibit for "models over-segment", used again in 2.7.

### 2.2 Benchmark (R)

- Main table: all 8 conditions, majority-of-3-runs label, accuracy, macro-F1, kappa,
  Uncertain rate, run stability, cost per 1,000 windows. Keep the existing paired
  video-clustered bootstrap with Holm adjustment for the v2 family; report the two v1 conditions
  as a within-model prompt contrast.
- Baselines: constant majority, per-species prior (leave-one-video-out). Keep, but present as
  context for macro-F1 rather than as the headline.
- **Change:** add a second evaluation set, Consensus-333, scored over all 7 labels, so
  abstention is scored rather than excluded. Preliminary: on the 14 human-consensus
  OutOfFrame/Uncertain windows, GPT-5.6 5f matches the human label on 79 to 86%, Opus and
  Sonnet 71%, Haiku 29%. This is a result the exclusion currently hides.

### 2.3 Agreement structure among raters (N)

The core exhibit for RQ2.

- Treat 2 humans + 8 conditions as 10 raters on 348 windows. Compute the pairwise kappa matrix
  (done, preliminary above), Krippendorff's alpha for the full set and for subsets
  (humans; GPT family; Claude family; all models), and a hierarchical clustering or MDS of
  raters from 1 - kappa.
- Expected picture: humans form one tight cluster; GPT conditions form a second; Opus and
  Sonnet a third; Haiku an outlier. Model family predicts a label better than prompt or
  frame count does.
- Inference: cluster bootstrap over videos for each kappa; report the contrast
  "mean model-model kappa minus mean model-human kappa" with a clustered interval.
- Output: kappa heatmap (Figure), dendrogram or MDS inset, one table of within- and
  between-group means.

### 2.4 Shared error: where and how consistent (R + N)

- Feeding to ObjectInteraction cell across all 8 conditions (exists). Keep the table.
- **New:** unanimity analysis across all 24 runs. Number of windows unanimous, accuracy of the
  unanimous label, and the composition of unanimous-wrong windows by species, class and video.
  Repeat for the 18 runs of the five functioning 3f/5f conditions (preliminary: 148 windows
  unanimous, 40 wrong, 35 of them gold Feeding called ObjectInteraction).
- **New:** per-video accuracy matrix, 14 videos x 8 conditions, with Spearman rank
  correlation across conditions. Preliminary: two elephant videos sit at 0.06 to 0.32 for every
  condition. This replaces the single-condition per-video figure with a cross-condition one.
- **New:** ensemble test. Majority over conditions, over all 24 runs, and over the "functioning"
  subset. Framing: if errors were independent, ensembling would gain; it does not.
- Inference: paired clustered bootstrap, ensemble minus best single condition.

### 2.5 What the models say they see: notes analysis (N)

- Keyword coding of the free-text notes into substrate categories (food words, object words,
  posture words, "no defined behavior" phrases), applied to all 8,352 rows. Report the
  cross-tab of (gold class x model label) against note category, per condition.
- Preliminary: the model's label tracks its stated substrate almost perfectly; the rationale
  is faithful, the premise is wrong.
- **New sub-finding, giraffes:** on gold-Feeding giraffe windows GPT-5.6 5f returns Uncertain
  on 50 of 219 per-run rows, and the notes read "giraffe remains standing stationary, does not
  match defined resting posture". This is a second, different taxonomy-boundary failure
  (Resting defined as lying or sitting), independent of the elephant feeder-ball case, and
  supports the same thesis from a second species. Quantify it: Uncertain rate on gold-Feeding
  by species and condition, and the share of those notes containing a standing/stationary
  phrase.
- Manual check: sample 40 elephant Feeding-to-ObjectInteraction windows and 40 giraffe
  Uncertain windows and hand-code the notes to validate the keyword coder (report agreement).
  This is annotation of existing text, not new labelling of video.

### 2.6 Levers a practitioner can pull without new data (R + N)

All paired on identical windows, clustered bootstrap, Holm across the family.

1. Frame density, 1/3/5 (exists).
2. Prompt version, v1 vs v2 on GPT and Opus (exists). Add the abstention decomposition
   (attempted-only accuracy) as a standard row.
3. Ensembling across conditions and runs (2.4).
4. Temporal smoothing: mode over +/-1 and +/-2 neighbouring windows within a video, applied
   to the majority-vote label. Preliminary: at most +0.02.
5. Confidence triage (exists for GPT) extended to all conditions, plus run-agreement triage.
6. **Taxonomy sensitivity:** re-score under merged label sets. (a) Feeding + ObjectInteraction;
   (b) Resting + Uncertain-for-standing (needs a rule; state it); (c) both. Report accuracy and
   macro-F1 for each condition and for the species prior under the same merge. Preliminary:
   under merge (a) GPT reaches 0.787 and the species prior 0.796, so the merge closes the
   accuracy gap to the prior while GPT's macro-F1 stays at 0.79 against the prior's 0.43.
   Framing: this is the only lever that moves the number, and it is a decision about the
   instrument, not the model.

Present 1 to 5 as a single "levers" table with paired deltas and intervals; 6 as its own table.

### 2.7 Use-case consequence: activity budgets and bouts (N)

The section that makes the paper relevant to zoo practice.

- Per-video activity budget (proportion of windows per label) for each human and each
  condition. Distance metric: total variation distance to annotator 1, with annotator 2 as
  the human reference point. Preliminary: 0.03 (human) versus 0.30 (best model) versus 0.64
  (Haiku).
- Species-level pooled budgets with the same metric; preliminary shows pandas are close
  (0.12 for GPT) and elephants far (0.42), which localises the practical damage.
- Bout structure: number of bouts and mean bout length per video, human versus model, using
  the transition counts from 2.1. Models over-segment; quantify by how much.
- Inference: cluster bootstrap over videos for mean TVD; paired model-minus-human-2 contrast.
- Output: stacked-bar budget figure (human 1, human 2, best model, per species) and a TVD
  table.

### 2.8 Reliability and calibration across models (N; triage part exists)

- Run-to-run reliability: pairwise run kappa and unanimous fraction for all conditions.
- Confidence calibration per condition: reliability diagram, expected calibration error,
  AUROC of confidence for correctness. Preliminary: GPT-5.6 reports mean confidence 0.89 at
  accuracy 0.63 (ECE 0.26); Opus and Sonnet report 0.72 to 0.74 at 0.55 to 0.56 (ECE 0.16 to
  0.19) with the higher AUROC; Haiku's confidence is uninformative (AUROC 0.57).
- Triage: existing GPT table generalised, plus run-agreement triage for every condition.
  Combine confidence and run agreement in one routing rule and report the operating points.

### 2.9 Cost (N, small)

- Cost per 1,000 windows by condition (preliminary: 3.6 to 40 USD) against accuracy and
  against macro-F1 as a Pareto plot. No human time was recorded, so no human cost comparison;
  say so.

---

## 3. Statistical protocol (pre-specified, applies everywhere)

- **Unit of resampling is the source video** (14 clusters). No window-level intervals anywhere.
  Keep the existing 3,000-replicate percentile cluster bootstrap. Because 14 clusters make
  percentile intervals mildly anti-conservative, also report the BCa or a wild cluster
  bootstrap for the headline contrasts as a sensitivity check.
- **All model comparisons are paired** on identical windows. Marginal accuracies are shown
  with their intervals once, to demonstrate they cannot rank models, and then not used.
- **Multiplicity:** Holm within each pre-declared family: (i) v2-family model/frame
  contrasts, (ii) levers table, (iii) rater-cluster contrasts. Prompt contrasts and taxonomy
  merges are reported as within-model or descriptive and are not adjusted across families.
- **Primary metrics:** accuracy and macro-F1 over the five substantive classes on Gold-319;
  kappa reported alongside. Consensus-333 with 7 labels is secondary.
- **Per-class claims:** none for Social (1 video) or ObjectInteraction (2 videos). Their rows
  appear with video counts attached. Keep this rule from the existing paper.
- **Model labels per condition:** majority of 3 runs, ties broken by the first run;
  per-run standard deviation reported separately. Unchanged.
- Every number in the paper regenerates from one script into one JSON, and the verifier
  script audits the LaTeX. Keep this pipeline; extend `paper_numbers.py` rather than
  replacing it.

---

## 4. Planned figures and tables

Figures

1. Rater kappa heatmap (10 raters) with dendrogram inset. New.
2. Per-video accuracy, 14 videos x 8 conditions, sorted, species-coloured. Replaces the
   existing single-condition figure.
3. Activity budgets: stacked bars, human 1 / human 2 / best model / Opus, per species. New.
4. Levers: paired deltas with intervals for frames, prompt, ensemble, smoothing, taxonomy
   merge, on one axis. New.
5. Reliability diagrams for the four models at 5 frames. New.
6. Cost versus accuracy and versus macro-F1. New.

Tables

1. Corpus and human reliability (exists, extended with the disagreement probe).
2. Main benchmark, 8 conditions (exists, add cost per 1,000 windows and Consensus-333 column).
3. Paired contrasts, v2 family (exists).
4. Within- and between-group rater agreement (new).
5. Unanimity across runs and its accuracy (new).
6. Feeding-to-ObjectInteraction cell, all conditions (exists), plus the giraffe
   Uncertain-on-Feeding cell (new).
7. Notes keyword cross-tab (new).
8. Taxonomy-merge sensitivity (new).
9. Activity-budget distances (new).
10. Calibration and triage summary, all conditions (new, absorbs the existing triage table).

---

## 5. Claims the data cannot support, to be stated up front

- No per-class inference on Social or ObjectInteraction.
- No welfare inference; the taxonomy has no stereotypy category.
- No claim about models beyond the aliases queried on 2026-08-31 and 2026-09-01.
- No generalisation beyond three large diurnal species on public zoo cameras.
- The taxonomy-merge result shows that a boundary is contested, not that the merged
  taxonomy is the right one; that is a domain decision.
- Human annotation cost is unmeasured; the cost section is model-only.
- Two annotators, neither a credentialed ethologist; annotator 1 is the budget reference by
  convention, annotator 2 is the human comparator, and the choice will be shown not to
  matter (swap and re-run as a sensitivity check).

---

## 6. Implementation plan

Reuse: `scripts/analyze_benchmark.py` (loaders, gold set, cluster bootstrap), the paired
and baseline blocks of `scripts/paper_numbers.py`, and the generate-verify pipeline.

New modules, in build order:

1. `raters.py`: rater matrix, kappa heatmap, Krippendorff's alpha, clustering (2.3).
2. `shared_error.py`: unanimity, per-video matrix, ensembles (2.4).
3. `notes_coding.py`: keyword coder, cross-tabs, giraffe Uncertain analysis, export of the
   80-window manual validation sample (2.5).
4. `levers.py`: smoothing, taxonomy merges, all-condition triage (2.6).
5. `budgets.py`: activity budgets, TVD, bouts (2.7).
6. `calibration.py`: ECE, AUROC, reliability diagrams (2.8).
7. Extend `paper_numbers.py` to call each module and emit into the same JSON; extend
   `verify_paper.py` unchanged in spirit.

Every module reads only the released CSVs. No API calls, no video.

---

## 7. Decisions to confirm before writing code

1. Paper framing: adopt the "consistent but different ethogram" thesis above (recommended), or
   keep the "confounded metric" framing and add the new sections as supporting material.
2. Whether the manual validation of the notes coder (80 windows of text, no video) is in
   scope. Recommended yes; it costs an hour and makes 2.5 defensible.
3. Whether to define a standing-rest merge rule for the giraffe case (2.6, merge b), or
   report the giraffe Uncertain-on-Feeding finding descriptively only.
