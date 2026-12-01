# Tiered analysis plan, grounded in comparable accepted papers

Companion to `ANALYSIS_OUTLINE.md`. That document proposes one full paper. This one asks a
narrower question: given what comparable accepted papers actually report, what is the bare
minimum analysis that makes this data publishable (Level 1), what makes it a solid paper
(Level 2), and what makes it a distinctive one (Level 3). Not all released data has to be used
at every level. Section 4 designs the text-only relabel experiment and reports a dry run.

---

## 1. What comparable accepted papers report

The closest work is small. Nothing published evaluates multimodal LLMs against humans on zoo
footage, so the comparison set is: animal behaviour with vision-language models (VLMs),
animal video benchmarks for multimodal LLMs, and LLM-versus-human coding studies in other
domains.

| Paper | Venue | Task and data | What the analysis contains |
|---|---|---|---|
| Dussert et al., Zero-shot animal behaviour classification with VLMs | Methods in Ecology and Evolution, 2025 | 131,537 camera-trap images, 3 ungulates, 3 behaviours (eating, moving, resting); labels from 30+ citizen-science votes with a 90%-agreement subset | 6 models (3 contrastive, 3 multimodal LLMs); accuracy and macro accuracy; per-species and per-behaviour; expected calibration error; an overlap index between predicted and human diel activity patterns; a context ablation (day/night prompt); qualitative error cases. Best model 97% accuracy, 90% activity overlap. |
| Rodent-Bench | NeurIPS 2025 | 6 rodent datasets, long videos, behaviours such as grooming, freezing, scratching, social | Gemini 2.5 Pro/Flash, Qwen-VL-Max; second-wise accuracy, macro F1, mAP, MCC; error taxonomy (temporal segmentation, malformed output). Explicitly notes the absence of a human baseline as a limitation. |
| Large VLMs for dog emotion recognition | Scientific Reports, 2025 | 2 x 1,000 images, layperson versus experimentally induced labels | 11 models, 3 prompt levels, accuracy and F1, confusion matrices, McNemar tests and bootstrap CIs, background-manipulation experiment showing reliance on context cues. |
| Ethogram definitions and multimodal LLMs in livestock | Animals (MDPI), 2025 | 655 published behaviour definitions; 18-image piglet recognition test | Shows structured definitions raise a 5-point expert-alignment score from 1.9 to 4.5. Very small evaluation. |
| Qualitative coding with GPT-4 | Journal of Learning Analytics, 2024 | Text coding against human coders | Cohen's kappa 0.72 to 0.95 by construct; zero-shot works where human agreement is high, few-shot where it is low. |
| LLMs versus human annotators in latent content analysis | Scientific Reports, 2025 | Sentiment, political leaning, sarcasm | Multiple LLMs, inter-rater reliability with humans and among models, per-construct breakdown. |
| MammAlps | CVPR 2025 | 6,135 wild-mammal clips, hierarchical behaviour labels | Dataset paper; supervised baselines, multimodal inputs. Reference point for what a behaviour benchmark reports. |
| BehaveAgent | bioRxiv 2025 (preprint) | Agent for zero-shot behaviour analysis across species | Tracking compared with two human annotators; notes run-to-run LLM variability as a limitation. |
| GPT-4o piglet activity | arXiv 2024 (preprint) | Piglet video clips | Five qualitative dimensions, no human comparison, no numbers in abstract. |

Recurring elements in the accepted papers: a described dataset with class counts, a stated
human labelling procedure with a reliability figure, several models under one protocol, accuracy
plus a class-balanced metric, per-class and per-species breakdowns, a confusion matrix, some
statistical treatment (bootstrap or McNemar), an explicit error analysis with mechanism, and a
limitations section. The stronger ones add a use-case-level metric (Dussert's activity-pattern
overlap), calibration, an ablation that tests a hypothesis about the mechanism (context cues in
the dog paper, definition structure in the livestock paper), and replication of runs.

Two things in this repository are rare or absent in the literature above: two independent
human annotators with kappa 0.94 on every window, and three replicate runs of every condition.
Both are worth foregrounding at every level.

---

## 2. The three levels

Each level is self-contained. Level 2 includes Level 1, Level 3 includes Level 2. The data
subset used is stated at each level. Everything uses the video-clustered bootstrap for
intervals and paired comparisons on identical windows, because the 14-video structure makes
window-level intervals wrong and no level should ship without that.

### Level 1: bare minimum for an applied methods paper

Target: a short paper or a methods note in an animal-behaviour, welfare, or ecology-methods
venue. Comparable to Dussert without the activity-pattern part.

Data used: both human annotators; the four models at 5 frames with prompt v2 (GPT-5.6, Opus 5,
Sonnet 5, Haiku 4.5); the reference model's notes. The frame ablation, prompt v1, and the
other runs are not needed, though majority-of-3 labels can be used silently as the label.

1. Corpus table: 14 videos, 3 species, 348 windows, class counts by species, selection
   procedure, what is and is not redistributed.
2. Human reliability: agreement count, kappa with clustered CI, per-class disagreement rate.
   Gold-319 definition and the 29 excluded windows.
3. Main table: four models; accuracy, macro-F1, kappa, Uncertain rate; clustered CIs on the
   marginals shown once with the warning that they cannot rank models; paired differences
   against the best model with Holm adjustment.
4. Baselines: constant majority and per-species prior fit leave-one-video-out. This is the
   "report a trivial covariate predictor" point and is cheap.
5. Per-class precision, recall, F1 for the best model with source-video counts per class;
   confusion matrix. No per-class claim for Social or ObjectInteraction.
6. Error analysis: the Feeding-to-ObjectInteraction cell across the four models, by species,
   with verbatim notes showing the feeder-device misidentification.
7. Limitations: annotator credentials, taxonomy gaps (standing rest, no stereotypy),
   coverage failure for two classes, unpinned model aliases, 14 clusters.

Outputs: 5 tables, 1 figure (per-video accuracy for the best model). Existing scripts produce
all of it; `paper_numbers.py` already emits every number.

### Level 2: a solid full paper

Target: a full paper in a methods-in-ecology, animal-welfare, or applied-AI venue. Adds the
things that separated the stronger accepted papers: replication, ablations, calibration, and a
use-case-level metric.

Data added: all 8 conditions and all 3 runs; confidence scores; notes for all conditions.

8. Replication: per-run accuracy standard deviation, run-to-run kappa, fraction of windows
   labelled identically across runs, per condition. Directly addresses the reproducibility
   limitation raised by BehaveAgent and Rodent-Bench.
9. Frame-density ablation (1/3/5 frames, GPT-5.6), paired and clustered.
10. Prompt ablation (v1 versus v2, GPT-5.6 and Opus 5), paired, with the abstention
    decomposition: attempted-only accuracy versus all-window accuracy.
11. Calibration: reliability diagrams, expected calibration error, AUROC of confidence for
    correctness, all conditions. Mirrors Dussert's ECE reporting. Confidence triage table
    generalised to every condition, plus run-agreement as a second routing signal.
12. Activity budgets: per-video and per-species behaviour proportions for each human and each
    condition; total-variation distance to annotator 1, with annotator 2 as the human
    reference. This is the analogue of Dussert's activity-pattern overlap and is what a zoo
    would actually consume. Preliminary: annotator 2 sits at 0.03, the best model at 0.30.
13. Scoring abstention: a second evaluation on Consensus-333 with all seven labels, reporting
    how often models match human OutOfFrame and Uncertain calls.
14. Taxonomy sensitivity: re-score under a Feeding + ObjectInteraction merge, models and
    species prior alike. Shows how much of the gap is one contested boundary.
15. Text-only relabel, arms A and B (section 4): does a reader model given only the note
    reproduce the original label, and does adding species change anything.

Outputs: Level 1 plus 5 tables and 3 figures (calibration, activity budgets, levers).

### Level 3: a distinctive paper

Target: the paper in `ANALYSIS_OUTLINE.md`, whose thesis is that models disagree with humans
systematically rather than noisily. Adds analyses that no comparable paper has run and that
the replicated, multi-model design uniquely supports.

16. Rater-agreement structure: kappa matrix over 2 humans and 8 conditions, Krippendorff's
    alpha by subgroup, clustering of raters. Preliminary: model-model kappa 0.53 versus
    model-human 0.40.
17. Shared error: unanimity across all 24 runs and its accuracy; cross-condition per-video
    accuracy matrix with rank correlation; ensembles across conditions and runs as a negative
    result. Preliminary: 59 windows unanimous across 24 runs, 54% correct.
18. Temporal structure: label transitions and bout lengths per video, human versus model;
    neighbour-window smoothing as a negative result.
19. Notes at scale: keyword coding of all 8,352 notes into substrate categories, cross-tabbed
    against gold and model label, with an 80-window manual validation of the coder. Includes
    the giraffe standing-rest finding as a second, independent boundary failure.
20. Text-only relabel, arm C (section 4): husbandry knowledge injected as text. Tests whether
    the gap is closable at the language layer at all.
21. Cost: USD per 1,000 windows against accuracy and macro-F1.
22. Sensitivity: swap the annotator used as reference; re-run headline contrasts under BCa or
    wild-cluster bootstrap; report gold-definition sensitivity.

Outputs: Level 2 plus 4 tables and 3 figures (rater heatmap with dendrogram, per-video matrix,
transitions).

---

## 3. Which level to aim for

Level 2 is the recommended target. Level 1 is publishable but would sit beside Dussert as a
smaller, noisier replication of "zero-shot works moderately". Level 2 has the replication,
calibration and activity-budget results that the accepted papers reward, and the corpus limits
(14 videos, two thin classes) are less exposed than in Level 3, where the rater-structure and
unanimity claims rest heavily on two elephant videos. Level 3 analyses can be run and reported
as a shorter section within a Level 2 paper rather than as its spine.

---

## 4. Text-only relabel from the notes

### Idea

Each model annotation already contains a short note describing what the model saw. A second
model that reads only the note, never the frames, can be asked for a label. This costs cents
per thousand items, sends no video, and separates two things the current data conflate:
what the model perceived and how it mapped perception to the taxonomy.

### Arms

| Arm | Input to the reader | What it tests |
|---|---|---|
| A, blind | taxonomy + note | Is the note a sufficient rationale? Agreement with the original label measures whether the label follows from the stated perception. |
| B, species | taxonomy + note + species | Does knowing the species change the mapping? |
| C, husbandry | taxonomy + note + species + a short zoo-husbandry paragraph (feeder balls and barrels are food devices; elephants and giraffes feed standing; standing still is not Resting) | Can the Feeding/ObjectInteraction boundary be moved with domain knowledge as text, and what does it cost on true ObjectInteraction windows? |

Reader: one fixed model (Opus 5 by default) for every note regardless of which model wrote it,
so the writer is the only thing that varies. A GPT reader is a straightforward extension using
the existing runner if provider symmetry is wanted.

Outcomes, per condition and arm: (1) sufficiency = P(reader label equals original label);
(2) accuracy and macro-F1 against Gold-319 after substituting the reader label and taking the
majority of three runs, with the paired video-clustered delta; (3) the Feeding-to-
ObjectInteraction count and ObjectInteraction recall; (4) the giraffe Uncertain rate on gold
Feeding windows.

Hypotheses, stated before running:
- H1: sufficiency is high (above 0.85) for arms A and B. The note already names the substrate
  the label follows from; the keyword coding in `explore_reframing.py` shows 83 to 95% of
  Feeding-called-ObjectInteraction notes name an object and under 30% name food.
- H2: arm C raises accuracy on elephants by moving ball and barrel windows to Feeding, and
  lowers ObjectInteraction recall, because the note does not say whether food was involved.
- H3: no arm reaches the species-prior accuracy of 0.75 on Gold-319.

### Dry run without API calls (rule-based bound on arm C)

A regular-expression stand-in for arm C (relabel ObjectInteraction to Feeding when the note
names a feeder-like object and a manipulation verb) gives an upper bound on what a text-only
husbandry pass can do:

| Condition | Accuracy before to after | Macro-F1 before to after | ObjectInteraction recall after |
|---|---|---|---|
| GPT-5.6, 5 frames, v2 | 0.639 to 0.737 | 0.653 to 0.699 | 0.93 to 0.50 |
| GPT-5.6, 3 frames, v2 | 0.630 to 0.705 | 0.625 to 0.654 | 0.93 to 0.50 |
| Opus 5, 5 frames, v2 | 0.561 to 0.652 | 0.561 to 0.585 | 0.43 to 0.14 |
| Sonnet 5, 5 frames, v2 | 0.545 to 0.611 | 0.582 to 0.611 | 0.71 to 0.50 |
| Haiku 4.5, 5 frames, v2 | 0.295 to 0.332 | 0.341 to 0.362 | 0.29 to 0.29 |

So a husbandry-aware text pass recovers roughly 0.07 to 0.10 accuracy on the functioning models
and still leaves every one below the species prior, while halving ObjectInteraction recall.

The reason is visible in the data. In one elephant video the same ball is coded Feeding by both
humans in most windows and ObjectInteraction in adjacent windows, and the model notes for those
windows are nearly identical ("remains stationary while touching a large ball with its trunk").
Whatever the annotators used to separate the two, such as food visibly dispensed or chewing, is
not in the note. The note is therefore not a sufficient statistic for the human label at this
boundary, and no text-only reader can be. That is a finding worth reporting regardless of how
the live arms come out: it locates the missing information in perception, not in the mapping.

### Live results (Opus 5 reader, run 2026-09-10, all 6,540 unique notes, all three arms)

Cost: about 105 USD in total (31.5 USD blind, 31.7 USD species, 41.5 USD husbandry). The
run stalled twice, once on credit and once on rate limits with 72 concurrent requests, and
resumed from the CSVs each time; every arm finished with zero failed items. Full results are
in `data/relabel_from_notes/summary_eval.csv`; the numbers below are from
`analysis/eval_relabel.py`.

**H1 confirmed, on both providers: the note is a sufficient rationale.** A reader given only
the taxonomy and the note reproduces the writer's label on 91 to 98% of rows in every one of
the eight conditions. On the reference condition (GPT-5.6, 5 frames, v2) the writer-reader
kappa over all 348 windows is 0.953; on Opus 5 v2 it is 0.937. The human-human kappa on the
video is 0.937. Pooled over 8,352 rows, Resting is reproduced 100%, OutOfFrame 99%, Social 99%,
Feeding 98%, ObjectInteraction 96%, Locomotion 94%. The one label that does not follow from the
note is Uncertain, reproduced 60%: the reader turns "stationary, no defined behaviour" into
Resting (189 of 481 rows). Adding species (arm B) changes nothing except that it pushes more
Uncertain rows to Resting (reproduced 50%); arm B is otherwise identical to arm A and is dropped.

**Mapping is not where the accuracy is lost.** Substituting the arm-A reader label moves gold
accuracy by at most +0.022 in any condition (Opus 5 v1: +0.022, clustered CI [+0.006, +0.038];
GPT-5.6 5f v1: +0.016 [0.000, +0.037]; GPT-5.6 5f v2: 0.000; six of eight conditions within
+0.01). Kappa against annotator 1 on the reference condition goes from 0.530 to 0.524.

**H2 confirmed: husbandry text moves the boundary but cannot separate feeder from toy.**

| Condition | Accuracy, A to C (clustered CI on the delta) | Feeding-to-OI errors | OI recall | Feeding recall | Uncertain rate | Elephant acc. | Giraffe acc. |
|---|---|---|---|---|---|---|---|
| GPT-5.6 5f v2 | 0.639 to 0.730 (-0.019, +0.225) | 47 to 7 | 0.93 to 0.50 | 0.47 to 0.72 | 0.07 to 0.12 | 0.51 to 0.78 | 0.56 to 0.54 |
| GPT-5.6 5f v1 | 0.611 to 0.693 (-0.026, +0.206) | 43 to 6 | 1.00 to 0.21 | 0.42 to 0.66 | 0.14 to 0.14 | 0.47 to 0.69 | 0.51 to 0.51 |
| GPT-5.6 3f v2 | 0.630 to 0.690 (-0.042, +0.185) | 45 to 10 | 0.93 to 0.36 | 0.49 to 0.70 | 0.07 to 0.12 | 0.54 to 0.76 | 0.56 to 0.49 |
| GPT-5.6 1f v2 | 0.527 to 0.586 (0.000, +0.135) | 42 to 17 | 0.79 to 0.50 | 0.43 to 0.59 | 0.07 to 0.09 | 0.44 to 0.59 | 0.51 to 0.53 |
| Opus 5 v2 | 0.561 to 0.627 (-0.006, +0.162) | 36 to 9 | 0.43 to 0.07 | 0.51 to 0.68 | 0.03 to 0.09 | 0.51 to 0.69 | 0.51 to 0.51 |
| Opus 5 v1 | 0.561 to 0.643 (+0.003, +0.186) | 39 to 10 | 0.50 to 0.21 | 0.48 to 0.67 | 0.05 to 0.09 | 0.50 to 0.70 | 0.53 to 0.54 |
| Sonnet 5 | 0.545 to 0.589 (-0.044, +0.145) | 41 to 16 | 0.71 to 0.50 | 0.44 to 0.60 | 0.00 to 0.17 | 0.48 to 0.65 | 0.54 to 0.47 |
| Haiku 4.5 | 0.295 to 0.342 (-0.034, +0.145) | 48 to 26 | 0.29 to 0.14 | 0.19 to 0.34 | 0.00 to 0.17 | 0.34 to 0.42 | 0.20 to 0.26 |

The gains are all on elephants (+0.15 to +0.27), pandas are untouched, and giraffes move by
under 0.07 in either direction. Every clustered interval on the accuracy delta includes zero
except Opus 5 v1, because the gain sits in two elephant videos. On the reference condition's
elephant notes that name a ball, barrel, box or fixture (178 per-run rows), arm C sends 154 of
155 gold-Feeding rows to Feeding, and also sends all 19 gold-ObjectInteraction rows to Feeding.
The notes for the two groups are the same sentence. Kappa against annotator 1 rises from 0.530
to 0.619 under arm C, against 0.937 between the two humans.

**H3 confirmed.** The best arm-C accuracy (0.730, GPT-5.6 5f v2) is below the species prior
(0.752), though closer than any un-relabelled model.

**Side effects of the husbandry paragraph.** Its standing-is-not-Resting clause moved 423 of
1,837 writer-Resting rows and 122 Locomotion rows to Uncertain, which is why the Uncertain
rate rises to 0.09 to 0.17 and giraffe accuracy dips in half the conditions: the clause enforces
the taxonomy as written, and the humans coded standing giraffes as Feeding, not Uncertain. Its
browsing clause did nothing: the 50 gold-Feeding giraffe rows the writer called Uncertain stay
Uncertain under arm C in every case, because the notes say only "standing stationary" and
never mention foliage or a feeder. Under arm B, with species known but no husbandry text, 35 of
those 50 go to Resting. The paragraph should be split into a feeder clause and a posture clause
and run as two arms; both are implemented in the script as `husbandry_feeder` and
`husbandry_posture` and have not been run.

### Cost and how to run

Unique (species, note) pairs across all 8 conditions: 6,540. Notes average 10.5 words.

| Arm | Estimated list-price cost on Opus 5 | With the Batches API |
|---|---|---|
| A, blind | about 25 USD | about 12 USD |
| B, species | about 25 USD | about 13 USD |
| C, husbandry | about 31 USD | about 16 USD |

`analysis/relabel_from_notes.py` implements the arms with deduplication, resumable output
under `data/relabel_from_notes/`, a `--limit` smoke test, `--estimate-only`, and `--eval`.
`analysis/eval_relabel.py` is the extended evaluation used for the results above. Measured
cost was 4.8 USD per 1,000 notes for the blind and species arms and 6.4 USD for the husbandry
arm (700 to 900 input tokens, 50 output tokens, effort low). Twelve workers per arm is the
practical ceiling before rate limits; 24 per arm across three arms stalled.

---

## 5. Sources

- Dussert et al. 2025, Methods in Ecology and Evolution: https://besjournals.onlinelibrary.wiley.com/doi/full/10.1111/2041-210X.70059 (preprint: https://www.biorxiv.org/content/10.1101/2024.04.05.588078v2)
- Rodent-Bench, NeurIPS 2025: https://arxiv.org/html/2602.18540 and https://neurips.cc/virtual/2025/loc/san-diego/125991
- Large vision language models in dog emotion recognition, Scientific Reports 2025: https://pmc.ncbi.nlm.nih.gov/articles/PMC12638295/
- Ethogram definitions and multimodal LLMs in livestock, Animals 2025: https://pmc.ncbi.nlm.nih.gov/articles/PMC12561510/
- Qualitative coding with GPT-4, Journal of Learning Analytics: https://learning-analytics.info/index.php/JLA/article/download/8575/7877/44307
- LLMs versus human annotators in latent content analysis, Scientific Reports 2025: https://www.nature.com/articles/s41598-025-96508-3
- MammAlps, CVPR 2025: https://openaccess.thecvf.com/content/CVPR2025/html/Gabeff_MammAlps_A_Multi-view_Video_Behavior_Monitoring_Dataset_of_Wild_Mammals_CVPR_2025_paper.html
- BehaveAgent, bioRxiv 2025: https://pmc.ncbi.nlm.nih.gov/articles/PMC12139829/
- GPT-4o piglet activity understanding, arXiv 2024: https://arxiv.org/abs/2406.09781
- K9-Bench, arXiv 2026: https://arxiv.org/pdf/2607.02680
- Chain-of-thought faithfulness in vision-language models, EMNLP Findings 2025: https://aclanthology.org/2025.findings-emnlp.723/


---

## 6. Modifications to the levels after the live run

The relabel experiment changes the plan in four ways.

1. **Promote the text-only relabel from Level 3 to Level 2, and reduce it to two arms.** It is
   the hypothesis-testing ablation the accepted papers reward (the analogue of the dog paper's
   background manipulation), it costs about 5 USD per 1,000 notes per arm, sends no video, and
   the result is clean: the mapping from perception to label is not where accuracy is lost
   (arm A, at most +0.02), and domain knowledge as text moves the boundary without separating
   feeder from toy (arm C). Arm B (species) is redundant with A and is dropped. Arm C is split
   into C-feeder and C-posture so the two clauses are measured separately.
2. **Add "the note is a sufficient statistic" as a Level 2 result and a Level 3 headline.**
   Writer-reader kappa 0.937 from a 12-word note equals the human-human kappa from the video.
   In the Level 3 rater-structure analysis the reader enters as an eleventh rater, which turns
   the notes column into a measured channel rather than a source of quotations.
3. **Re-scope the mechanism claim.** The current paper says the gap is domain knowledge, not
   specification. The live run sharpens this: the missing information (was food coming out of
   the ball; was the giraffe's head in browse) is absent from what the model reports seeing,
   so it is a perception gap, and it is not recoverable at the language layer by any prompt,
   rule or reader. Level 1's error analysis should say this in one sentence; Level 2 and 3
   carry the evidence.
4. **Add Uncertain and standing posture as a second, quantified boundary failure.** Uncertain
   is the only label the reader cannot recover from the note (59%), and enforcing the
   taxonomy's lying-or-sitting definition of Resting at the text layer lowers giraffe
   accuracy because the humans coded standing giraffes as Feeding. This belongs in Level 2's
   taxonomy-sensitivity section next to the Feeding + ObjectInteraction merge, as a second
   merge (Resting + standing-Uncertain).

Two things do not change. The species-prior baseline stays in Level 1, and no level uses
window-level intervals. The provider-invariance question is answered: the sufficiency result
and the boundary result hold on all four GPT-5.6 conditions and all four Claude conditions,
so the "shared across providers" language in Level 3 can rest on the relabel evidence. The
remaining follow-ups are the two split arms (about 70 USD together, or half through the
Batches API) and, optionally, a second reader model to show the result is not specific to an
Opus 5 reader.

### Revised levels, in brief

**Level 1 (bare minimum).** Corpus and selection; human reliability with clustered CI and
per-class disagreement; four models at 5 frames prompt v2, accuracy, macro-F1, kappa, paired
Holm-adjusted contrasts; constant and per-species baselines; per-class and confusion for the
best model with video counts; Feeding-to-ObjectInteraction cell by species with notes and the
one-sentence perception-gap statement; limitations. Five tables, one figure. No relabel.

**Level 2 (recommended).** Level 1 plus: replication statistics; frame and prompt ablations
with the abstention decomposition; calibration and triage for all conditions; activity-budget
distance per video and species; 7-label scoring on Consensus-333; taxonomy sensitivity with two
merges; the text-only relabel, arms A and C-feeder and C-posture, reported as sufficiency,
paired gold delta, boundary counts and ObjectInteraction recall. About ten tables, four figures.

**Level 3 (distinctive).** Level 2 plus: rater-agreement structure with the reader as an
eleventh rater; unanimity across runs; per-video difficulty matrix; ensembling and smoothing
as negative results; notes keyword coding at scale with manual validation; bout structure;
cost; annotator-swap and bootstrap-method sensitivity; provider invariance of the sufficiency
and boundary results (now established on all eight conditions).
