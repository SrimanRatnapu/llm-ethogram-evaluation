---
title: "Zero-shot multimodal language models as ethogram annotators on zoo webcam footage: where they disagree with human observers, and what their own descriptions reveal"
author: "Sriman Ratnapu (University of California, Santa Cruz)"
date: ""
abstract: |
  Multimodal large language models can label animal behaviour from video frames and a written taxonomy with no training data, but an agreement figure against human annotators says little about where disagreement arises. We evaluated GPT-5.6, Claude Opus 5, Claude Sonnet 5 and Claude Haiku 4.5 against two independent human annotators (kappa 0.937) on 348 ten-second windows from 14 zoo webcam recordings of elephants, giraffes and giant pandas, with three runs per model and intervals that resample source videos and camera sources rather than windows. Accuracy on the 319 consensus windows was 0.295 to 0.639. No model exceeded a per-species lookup table (0.752) on accuracy or kappa; only GPT-5.6 exceeded it on macro-F1, and only on bootstrap intervals. Between a third and two thirds of each model's errors fell in three species-specific cells: elephants at enrichment feeders labelled ObjectInteraction, standing giraffes labelled Uncertain or Resting, and sitting pandas described as eating but coded Resting by the humans. Re-deriving each label from the model's own 15-word description, without frames, reproduced it on 94% to 98% of annotations and changed accuracy by at most 0.009; read cell by cell, the descriptions point to three candidate explanations, in the input, in the taxonomy's application, and in the human labels, and husbandry knowledge given to the text-only reader moved the elephant boundary without separating feeder use from object play. Per-video label proportions from the best model were 0.298 (total variation) from one annotator's, against 0.029 between the two annotators. On this exploratory case study, the models' descriptions are a cheap way to find the windows that need human review; establishing why they disagree needs expert-validated labels and a human control on the same frames.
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

The corpus is 348 non-overlapping 10-second windows drawn from 14 publicly available YouTube recordings of zoo webcams: elephants (132 windows, 5 videos), giraffes (96, 4 videos) and giant pandas (120, 5 videos). The recordings come from fixed, institution-operated public webcams: the San Diego Zoo Safari Park elephant cam (three videos, the institution's own channel), the Houston Zoo elephant and giraffe cams (two videos, published by the zoo's webcam operator), and the Wolong panda yard cam published by Explore.org (five videos, two of them highlight compilations); one elephant video is a third-party re-upload of a zoo webcam stream, and three giraffe videos were no longer available online at the time of writing, so their source channel cannot be confirmed (Table S4). The footage is therefore of the kind a monitoring programme would produce, with fixed cameras and no operator framing, though the compilations and the third-party upload contain cuts. Windows were cut in runs of consecutive clips within each video, and clips were selected to cover the target behaviours rather than to reflect natural frequencies, so reported frequencies are not prevalence estimates. Videos are referred to as V1 to V14 in this paper; the released manifest gives their identifiers and timestamps, so the institutions are identifiable from it, and we report no per-enclosure result beyond the per-video accuracies needed to show clustering. The footage is not redistributed. No animal was handled or disturbed; the study observes footage the institutions published for public viewing and falls outside animal-research ethical review. The husbandry status of every object in the footage (whether a ball or barrel contained food at the time) was inferred by the annotators from the video and was not confirmed by any institution.

Class prevalence tracks species: 60% of elephant windows and 77% of giraffe windows are Feeding, and 75% of panda windows are Resting. This matters for everything that follows.

## Human annotation

Two annotators independently labelled all 348 windows, viewing each full-motion 10-second clip, by focal-animal sampling [@altmann1974]. The written instructions given to both annotators consisted of the label definitions below and a focal-animal rule: a single focal individual was predefined for each source clip on the basis of consistent visibility, typically the largest or most centrally visible animal at the start of the clip, and held across all windows of that clip; every annotation refers to that individual, and a window in which it is not visible for most of the interval is OutOfFrame. The taxonomy has seven mutually exclusive labels: Resting (lying or sitting with no locomotion), Locomotion, Feeding (eating or manipulating food), Social, ObjectInteraction (manipulating toys or enclosure objects that are not food), OutOfFrame, and Uncertain (no single behaviour occupies more than half the window). Each window receives the label occupying the majority of the interval. The written definitions were the same as those later given to the models. The taxonomy has no precedence rule for windows in which two definitions apply (a sitting animal eating; an animal working a food-containing device), no category for standing rest or rumination, and no stereotypy category, and the annotators were not given a written rule for feeder devices. Where such windows arise, the label reflects each annotator's judgement, and the section on human labels at the boundaries shows where that judgement was applied inconsistently. Annotator 1 is the author, whose training in animal observation is a volunteer zoo-education role (Teen Wild Guide, Oakland Zoo), which included familiarity with enrichment and feeding devices but no formal ethological training; annotator 2 had no training in animal behaviour. The two annotated independently from those written instructions and did not confer; neither is a credentialed ethologist. All human annotation was completed before any model was run, so no human label was influenced by model output.

The evaluation set is the 319 windows on which both annotators agree and the label is one of the five substantive behaviours; we call it the consensus reference set and write it as Consensus-319. Agreement between two observers does not establish that a shared label is behaviourally correct, and the section on human labels at the boundaries examines where it may not be. The 29 excluded windows are the 15 disagreements and the consensus OutOfFrame and Uncertain windows. The disagreements are not spread evenly: 10 of 15 are elephant windows and 8 fall in the two elephant videos that also contain the feeder devices discussed below, so the gold set is slightly easier than the corpus at exactly the boundary under study. Consensus-319 contains Feeding from 10 videos, Locomotion from 9, Resting from 9, ObjectInteraction from 2 and Social from 1. We make no per-class claim for the last two.

## Models and inference

We evaluated GPT-5.6 (OpenAI) and Claude Opus 5, Claude Sonnet 5 and Claude Haiku 4.5 (Anthropic), queried by provider alias on 2026-08-31 and 2026-09-01 at provider-default reasoning effort. Each window was represented by 5 JPEG still frames extracted at 1, 2, 4, 6, 8 s; the models never received video, audio, or the final two seconds of any window. The prompt gave a focal-animal rule (the largest animal, or the one showing most of its body, in the first frame of the window) and the taxonomy verbatim. This differs from the human protocol in one respect: the humans fixed the focal individual once per source clip and tracked it across windows, whereas the model, which has no memory across windows, re-selects it in every window. In multi-animal scenes the two rules can pick different individuals, and such a window scores as an error even when the model's label is right for the animal it chose; we did not quantify this, and it can only inflate the disagreement reported here. The prompt required a JSON response with a label, a confidence in [0, 1], and a free-text note of at most 15 words giving the reason; the label precedes the note in the response schema. Every condition was run 3 times over the full corpus. The label used for evaluation is the majority across runs, with three-way ties (at most four windows per model) resolved to the alphabetically first label; per-run spread is reported separately, and the conclusions are unchanged when each run is scored alone. GPT-5.6 was additionally run at 1 frame (at 5 s) and 3 frames (at 1, 5, 9 s). In total 8 conditions produced 8352 annotations, each with a note, at a cost of about 141.59 USD.

## Re-labelling from the note alone

Every annotation carries the model's description of what it saw. We sent each unique (species, note) pair, 6540 in all, to a single reader model (Claude Opus 5, low reasoning effort) with no frames, under two conditions. Arm A gave the taxonomy and the note. Arm C gave the taxonomy, the note, the species, and a short zoo-husbandry paragraph stating that balls, barrels, hanging fixtures and boxes in enclosures are usually food-delivery devices and that an animal working one is most often extracting food; that elephants and giraffes feed standing; and that a standing animal is not Resting under this taxonomy, so Uncertain should be preferred over Resting when the note gives no other behaviour. The two clauses were not tested separately. The reader returned a label under the same schema; total cost was about 105 USD. We report (i) rationale sufficiency, the proportion of annotations whose label the reader reproduces from the note, in the sense of the explainability literature (a rationale is sufficient if the label can be recovered from it, which does not establish that it is faithful to the evidence the writer used); (ii) writer-reader agreement; and (iii) accuracy against Consensus-319 after substituting the reader's label, paired against the original. A third arm that added species without the husbandry text was run and was identical to arm A in every condition, because 94% of notes name the species; it is not reported further.

## Statistical analysis

Windows are consecutive clips within 14 videos and are not independent: the probability that a gold window carries the same label as its predecessor is 0.807, and the intra-class correlation of per-window correctness gives a design effect of 6.85 to 8.97 and an effective sample of 36 to 46 windows depending on the model (Table S1). Every interval is a 95% interval over the 14 source videos. Marginal accuracies are shown with percentile video-bootstrap intervals once, to demonstrate that they cannot rank models, and are not used to. Model comparisons are paired: each replicate computes the difference between two labelers on the identical resampled windows. Because percentile intervals are anti-conservative with 14 clusters, every headline paired contrast is reported three ways: the 3000-replicate percentile video bootstrap, its bias-corrected and accelerated (BCa) version with jackknife-over-videos acceleration, and a t-interval on the 14 per-video paired differences, with a sign-flip permutation p-value on the same differences. Bootstrap p-values are the inverted percentile interval and are floored at 1/3000, so values at the floor are reported as p < 0.001. Where a family of comparisons is reported we give Holm-adjusted p-values over the family. We report agreement as Cohen's kappa [@cohen1960], and model quality as accuracy, macro-F1 over the five substantive classes, and macro-F1 over the three classes present in at least nine videos. Two baselines are computed: the constant majority label, and a per-species prior that assigns each species its modal gold label, fit leave-one-video-out; no single video changes any species' modal label, so the prior is identical to its in-sample version. For the use-case analysis we compute each rater's behaviour-label proportions per video and their total variation distance (TVD) from annotator 1's, over the seven labels and over the five substantive labels renormalised, and report paired per-video differences from annotator 2. The primary estimand for every paired contrast is the pooled (window-weighted) difference over Consensus-319, with the video bootstrap as its inference; the t-interval and sign-flip test are a separate video-level analysis whose estimand is the mean of per-video differences, and its own point estimate is shown beside it. The 14 videos are also not 14 independent cameras: three are recordings of one San Diego Zoo Safari Park elephant camera, five are recordings or compilations of one Explore.org Wolong panda camera, and two come from Houston Zoo cameras, so we repeat every headline interval with clustering by camera source (8 clusters, the three unavailable giraffe videos each treated as its own camera) and report the result beside the video-clustered one. All code and labels are released; every number in this paper is regenerated from the released files by one script.

# Results

## Human reliability

The annotators agree on 333 of 348 windows, kappa 0.937 (95% CI [0.882, 0.976]). The 15 disagreements concentrate in the elephant videos as noted above.

## Benchmark

Table 1 gives the four models. Marginal intervals are 0.26 to 0.32 wide and overlap for every pair of models except GPT-5.6 against Haiku 4.5; they are shown once and are not used to rank models. Within a model, labels are stable: run-to-run kappa is 0.837 for GPT-5.6, 0.924 for Opus 5, 0.960 for Sonnet 5 and 0.857 for Haiku 4.5.

Table 1. Benchmark on Consensus-319. Label is the majority of 3 runs; run SD is the standard deviation of per-run accuracy; Kappa is against gold; Declined is the fraction of gold windows the model labelled Uncertain or OutOfFrame (scored as errors); Stable is the fraction of windows labelled identically in all runs. Cost is for a single run; the majority-of-three label costs three times the figure shown. Intervals are percentile video bootstraps.

| Model | Accuracy [95% CI] | Run SD | Macro-F1 (5 classes) [95% CI] | Kappa | Declined | Stable | USD per 1,000 windows, one run |
|---|---|---|---|---|---|---|---|
| GPT-5.6 | 0.639 [0.478, 0.781] | 0.014 | 0.653 [0.409, 0.765] | 0.530 | 0.075 | 0.81 | 9.27 |
| Claude Opus 5 | 0.561 [0.405, 0.727] | 0.008 | 0.561 [0.318, 0.626] | 0.408 | 0.034 | 0.92 | 39.93 |
| Claude Sonnet 5 | 0.545 [0.401, 0.697] | 0.002 | 0.582 [0.319, 0.672] | 0.382 | 0.016 | 0.95 | 23.44 |
| Claude Haiku 4.5 | 0.295 [0.177, 0.432] | 0.008 | 0.341 [0.155, 0.414] | 0.078 | 0.000 | 0.84 | 6.63 |

Paired against GPT-5.6 (Table 2), Haiku 4.5 is below under every interval method. Sonnet 5 is below on the percentile and BCa intervals but its t-interval and sign-flip test reach the threshold only marginally and its Holm-adjusted p is at the boundary; we do not treat it as established. Opus 5 is not separated.

Table 2. Paired accuracy differences against GPT-5.6. The pooled difference is the primary estimand, with percentile and BCa video-bootstrap intervals and the BCa interval re-clustered by camera source. The per-video mean, its t-interval and the sign-flip p are a separate video-level analysis of the mean of 14 per-video differences. Holm is over the three bootstrap p-values.

| Model | Pooled difference | Percentile 95% CI | BCa 95% CI | Camera-clustered BCa | Per-video mean | t 95% CI | Sign-flip p | Holm p |
|---|---|---|---|---|---|---|---|---|
| Claude Haiku 4.5 | -0.345 | [-0.519, -0.174] | [-0.513, -0.165] | [-0.516, -0.127] | -0.341 | [-0.539, -0.142] | 0.004 | < 0.001 |
| Claude Sonnet 5 | -0.094 | [-0.175, -0.015] | [-0.174, -0.015] | [-0.184, +0.010] | -0.102 | [-0.197, -0.007] | 0.041 | 0.049 |
| Claude Opus 5 | -0.078 | [-0.186, +0.017] | [-0.192, +0.013] | [-0.155, +0.000] | -0.079 | [-0.194, +0.036] | 0.159 | 0.125 |

## The benchmark against a covariate baseline

A constant Feeding label scores 0.486. A per-species prior, mapping elephants and giraffes to Feeding and pandas to Resting, scores 0.752 accuracy, 0.336 five-class macro-F1 and 0.570 kappa. It examines no pixels, and it is above every model on accuracy and on kappa. Table 3 makes the comparison paired, under all three interval methods, with Holm adjustment over the eight accuracy and macro-F1 tests.

Table 3. Model minus per-species prior, paired. The pooled difference is the primary estimand, with percentile and BCa video-bootstrap intervals and the BCa interval re-clustered by camera source. The per-video mean is the estimand of the separate video-level analysis; its t-interval and sign-flip test are given for accuracy only, because per-video macro-F1 scores absent classes as zero (so the per-video mean differs from the pooled difference, as the two columns show) and per-video kappa is undefined in three single-label videos. Holm is over the eight accuracy and macro-F1 bootstrap p-values; kappa is outside that family and is descriptive.

| Model | Metric | Pooled difference | Percentile 95% CI | BCa 95% CI | Camera-clustered BCa | Per-video mean | t 95% CI | Sign-flip p | Holm p |
|---|---|---|---|---|---|---|---|---|---|
| GPT-5.6 | Accuracy | -0.113 | [-0.295, +0.091] | [-0.278, +0.108] | [-0.367, +0.025] | -0.105 | [-0.307, +0.097] | 0.285 | 0.523 |
| GPT-5.6 | Macro-F1 (5) | +0.317 | [+0.073, +0.448] | [+0.095, +0.528] | [+0.097, +0.432] | +0.100 | n/a | n/a | 0.002 |
| GPT-5.6 | Kappa | -0.039 | [-0.244, +0.237] | [-0.222, +0.296] | [-0.304, +0.229] | n/a | n/a | n/a | not in family |
| Claude Opus 5 | Accuracy | -0.191 | [-0.356, -0.013] | [-0.356, -0.013] | [-0.393, -0.062] | -0.184 | [-0.373, +0.005] | 0.061 | 0.200 |
| Claude Opus 5 | Macro-F1 (5) | +0.225 | [-0.023, +0.297] | [+0.062, +0.365] | [+0.032, +0.309] | +0.038 | n/a | n/a | 0.467 |
| Claude Opus 5 | Kappa | -0.162 | [-0.373, +0.084] | [-0.372, +0.086] | [-0.405, +0.191] | n/a | n/a | n/a | not in family |
| Claude Sonnet 5 | Accuracy | -0.207 | [-0.373, -0.019] | [-0.361, +0.003] | [-0.403, -0.093] | -0.207 | [-0.394, -0.019] | 0.037 | 0.200 |
| Claude Sonnet 5 | Macro-F1 (5) | +0.246 | [-0.014, +0.344] | [+0.027, +0.437] | [+0.024, +0.393] | +0.057 | n/a | n/a | 0.467 |
| Claude Sonnet 5 | Kappa | -0.188 | [-0.408, +0.096] | [-0.377, +0.153] | [-0.511, +0.268] | n/a | n/a | n/a | not in family |
| Claude Haiku 4.5 | Accuracy | -0.458 | [-0.658, -0.228] | [-0.642, -0.210] | [-0.668, -0.274] | -0.446 | [-0.681, -0.212] | 0.003 | 0.002 |
| Claude Haiku 4.5 | Macro-F1 (5) | +0.005 | [-0.205, +0.110] | [-0.139, +0.205] | [-0.183, +0.194] | -0.019 | n/a | n/a | 0.749 |
| Claude Haiku 4.5 | Kappa | -0.492 | [-0.811, -0.135] | [-0.823, -0.145] | [-0.931, +0.142] | n/a | n/a | n/a | not in family |

On accuracy, Haiku 4.5 is below the prior under every method; Opus 5 is below it on the percentile and BCa intervals and Sonnet 5 on the percentile and t-intervals, but neither survives Holm adjustment over the family, and GPT-5.6 is not separated. On five-class macro-F1, GPT-5.6 is above the prior on both bootstrap intervals (+0.317, percentile [+0.073, +0.448], BCa [+0.095, +0.528]; Holm p 0.002), and Opus 5 and Sonnet 5 are above it on the BCa interval only; the prior can never emit Locomotion, Social or ObjectInteraction, and part of the advantage comes from two classes drawn from one and two videos. Restricting macro-F1 to the three classes present in at least nine videos (Table 4) leaves GPT-5.6 above the prior on the bootstrap intervals (+0.158, percentile [+0.053, +0.241]), but not on the camera-clustered BCa interval ([-0.106, +0.225]); the separate video-level analysis, whose estimand is the mean of per-video differences (+0.118), has a t-interval that includes zero ([-0.008, +0.243], sign-flip p 0.068, 7 of 14 videos positive). We report the pooled result as the finding and the video-level result as the caution that it rests on half of the videos. Opus 5 and Sonnet 5 are not separated from the prior on the three-class metric under any method. On kappa no model is above the prior.

Clustering by camera source instead of by video (Table 3, camera-clustered column) gives 8 clusters, the largest of which (the Wolong panda camera, five videos) is also the most homogeneous, so intervals do not uniformly widen. Under that clustering the contrasts whose BCa interval excludes zero are: GPT-5.6 above the prior on five-class macro-F1 ([+0.097, +0.432]); Claude Opus 5 below the prior on accuracy ([-0.393, -0.062]); Claude Opus 5 above the prior on five-class macro-F1 ([+0.032, +0.309]); Claude Sonnet 5 below the prior on accuracy ([-0.403, -0.093]); Claude Sonnet 5 above the prior on five-class macro-F1 ([+0.024, +0.393]); Claude Haiku 4.5 below the prior on accuracy ([-0.668, -0.274]). The others include zero.

Table 4. Three-class macro-F1 (Feeding, Locomotion, Resting), model and prior. The pooled difference and its bootstrap intervals are the primary analysis; the per-video mean with its t-interval and sign-flip test is the separate video-level analysis. The two estimands differ here as well, because 9 of 14 videos lack at least one of the three classes and score it as zero.

| Model | Model macro-F1 | Prior macro-F1 | Pooled difference | Percentile 95% CI | BCa 95% CI | Camera-clustered BCa | Per-video mean | t 95% CI | Sign-flip p |
|---|---|---|---|---|---|---|---|---|---|
| GPT-5.6 | 0.718 | 0.559 | +0.158 | [+0.053, +0.241] | [+0.060, +0.248] | [-0.106, +0.225] | +0.118 | [-0.008, +0.243] | 0.068 |
| Claude Opus 5 | 0.596 | 0.559 | +0.037 | [-0.118, +0.161] | [-0.099, +0.174] | [-0.073, +0.127] | +0.032 | [-0.091, +0.154] | 0.593 |
| Claude Sonnet 5 | 0.591 | 0.559 | +0.031 | [-0.087, +0.128] | [-0.068, +0.142] | [-0.112, +0.180] | +0.049 | [-0.042, +0.140] | 0.272 |
| Claude Haiku 4.5 | 0.326 | 0.559 | -0.234 | [-0.387, -0.075] | [-0.373, -0.055] | [-0.415, +0.002] | -0.059 | [-0.188, +0.069] | 0.326 |

Read without the baseline, an accuracy of 0.639 against a human-human raw agreement of 0.957 on all 348 windows suggests moderate performance. Read with it, most of that accuracy is the corpus. The prior's 0.752 is a property of a corpus whose prevalence the authors chose, and is not a transferable benchmark; the point is that any corpus in which class prevalence tracks species will have such a prior, and it should be reported.

Models are also penalised for declining. Table 5 gives coverage and accuracy on covered windows; GPT-5.6 declines 7% of gold windows and reaches 0.692 on the rest, still below the prior.

Table 5. Coverage (fraction of gold windows given a substantive label) and accuracy on covered windows.

| Model | Coverage | Accuracy on covered | Declined windows |
|---|---|---|---|
| GPT-5.6 | 0.925 | 0.692 | 24 |
| Claude Opus 5 | 0.966 | 0.581 | 11 |
| Claude Sonnet 5 | 0.984 | 0.554 | 5 |
| Claude Haiku 4.5 | 1.000 | 0.295 | 0 |

## Frame density

Table 6 gives GPT-5.6 at one, three and five stills. One is worse than five (-0.113, [-0.187, -0.042]); three are not distinguishable from five (-0.009, [-0.057, +0.033]) at 31% lower cost, which is an absence of evidence of a difference at an effective sample near 36, not evidence of equivalence. The three conditions also span different parts of the window. The two boundary cells introduced below change little across the three conditions, which bears on the interpretation of those cells (see Discussion).

Table 6. Frame-density ablation, GPT-5.6, paired against five frames, with the elephant cell (gold-Feeding elephant windows labelled ObjectInteraction) and the giraffe cell (gold-Feeding giraffe windows labelled Uncertain / Resting) at each density.

| Frames | Accuracy | Macro-F1 | Difference vs 5 frames [95% CI] | Elephant cell | Giraffe cell (Unc / Rest) | Stable | USD per 1,000 windows, one run |
|---|---|---|---|---|---|---|---|
| 1 | 0.527 | 0.495 | -0.113 [-0.187, -0.042] | 37 | 18 / 1 | 0.70 | 3.63 |
| 3 | 0.630 | 0.625 | -0.009 [-0.057, +0.033] | 42 | 19 / 8 | 0.77 | 6.35 |
| 5 | 0.639 | 0.653 | +0.000 [+0.000, +0.000] | 43 | 16 / 9 | 0.81 | 9.27 |

## Where the disagreement is

Per-species accuracy (Table 7, point estimates only, since each species is four or five videos) has the same ordering for the three higher-accuracy models: pandas high, giraffes and elephants low. Figure 1 shows the same at the level of source videos: two elephant videos and two giraffe videos sit near the bottom for the three higher-accuracy models (mean Spearman rank correlation of per-video accuracy across models 0.52).

Table 7. Accuracy by species, Consensus-319.

| Model | Elephants (5 videos) | Giraffes (4 videos) | Pandas (5 videos) |
|---|---|---|---|
| GPT-5.6 | 0.51 | 0.56 | 0.84 |
| Claude Opus 5 | 0.51 | 0.51 | 0.66 |
| Claude Sonnet 5 | 0.47 | 0.54 | 0.62 |
| Claude Haiku 4.5 | 0.34 | 0.20 | 0.32 |

![Figure 1. Per-video accuracy for the four models, sorted by GPT-5.6. The dashed line is the per-species prior. The colour bar under each video gives the species. The same four videos are lowest for GPT-5.6, Opus 5 and Sonnet 5.](figures/fig1_per_video.png)

The confusion matrix for GPT-5.6 (Table 8) localises the errors. Table 9 gives three boundary cells for all four models. The first two are model errors against gold: gold-Feeding elephant windows labelled ObjectInteraction, and gold-Feeding giraffe windows labelled Uncertain, Resting or Locomotion. Together the first two hold 32% to 59% of each model's errors. The third runs the other way: gold-Resting panda windows that the models label Feeding.

Table 8. Confusion matrix, GPT-5.6, Consensus-319. Rows are gold, columns are the model.

| Gold \ Model | Feeding | Locomotion | ObjectInteraction | Resting | Social | OutOfFrame | Uncertain | Total |
|---|---|---|---|---|---|---|---|---|
| Feeding | 73 | 5 | 47 | 9 | 5 | 0 | 16 | 155 |
| Locomotion | 0 | 31 | 3 | 1 | 0 | 1 | 3 | 39 |
| ObjectInteraction | 0 | 1 | 13 | 0 | 0 | 0 | 0 | 14 |
| Resting | 5 | 12 | 2 | 76 | 0 | 0 | 4 | 99 |
| Social | 0 | 0 | 1 | 0 | 11 | 0 | 0 | 12 |

Table 9. Boundary cells. Elephant cell: gold-Feeding elephant windows labelled ObjectInteraction. Giraffe cell: gold-Feeding giraffe windows, split by model label. Panda cell: gold-Resting panda windows labelled Feeding. Share is the fraction of the model's errors in the elephant cell plus the giraffe Uncertain and Resting cells.

| Model | Total errors | Elephant cell | Giraffe: Uncertain | Giraffe: Resting | Giraffe: Locomotion | Panda cell | Share |
|---|---|---|---|---|---|---|---|
| GPT-5.6 | 115 | 43 / 78 | 16 | 9 | 2 | 3 / 89 | 0.59 |
| Claude Opus 5 | 140 | 36 / 78 | 7 | 2 | 27 | 14 / 89 | 0.32 |
| Claude Sonnet 5 | 145 | 41 / 78 | 1 | 30 | 3 | 16 / 89 | 0.50 |
| Claude Haiku 4.5 | 225 | 33 / 78 | 0 | 43 | 11 | 35 / 89 | 0.34 |

The elephant cell is two videos and, mostly, one object: 24 of GPT-5.6's 43 cell windows come from V6, and the gold ObjectInteraction windows come from the same two videos.

## What the descriptions say

The models' notes state what they saw. Table 10 classifies every note in each cell by whether it names food or a feeder, explicitly denies feeding, or is silent on food, and gives, for each model, how many of its Resting labels on gold windows describe a standing animal.

Table 10. Note content by cell (per-run annotations): names food or feeder / denies feeding / silent. Panda Feeding rows: gold-Resting panda annotations the model labelled Feeding. Last column: Resting labels on gold windows whose note says the animal is standing, over all Resting labels.

| Model | Elephant cell | Giraffe cell (Unc + Rest) | Panda gold-Resting | Panda Feeding rows | Standing labelled Resting |
|---|---|---|---|---|---|
| GPT-5.6 | 0 / 0 / 128 (n=128) | 0 / 2 / 76 (n=78) | 18 / 0 / 249 (n=267) | 12 | 11 / 258 |
| Claude Opus 5 | 28 / 5 / 75 (n=108) | 0 / 8 / 20 (n=28) | 44 / 46 / 177 (n=267) | 42 | 8 / 171 |
| Claude Sonnet 5 | 2 / 3 / 118 (n=123) | 1 / 53 / 41 (n=95) | 48 / 35 / 184 (n=267) | 47 | 117 / 278 |
| Claude Haiku 4.5 | 2 / 0 / 99 (n=101) | 0 / 1 / 129 (n=130) | 113 / 1 / 153 (n=267) | 101 | 164 / 256 |

Three different patterns appear in the descriptions. Each is a candidate explanation: a 15-word note written after the label can omit what the model saw, naming a feeder does not establish that food was being taken, and a note mentioning chewing does not establish that the human label was wrong.

**Elephant cell.** For GPT-5.6, Sonnet 5 and Haiku 4.5 the notes in the elephant cell are silent on food in almost every row: "Focal elephant repeatedly manipulates the large ball with its trunk", "Elephant remains stationary while manipulating a hanging enclosure fixture with its trunk". The objects are feeder balls, barrels and browse fixtures, and the humans coded these windows as Feeding. These descriptions are compatible with the human label but do not contain the feature that would decide it. Opus 5 is partly different: 28 of its 108 cell rows (26%) name a feeder or food ("manipulates large ball feeder with trunk", "trunk probing hole in enrichment feeder device") and the label is still ObjectInteraction. For that model the description contains the cue and the taxonomy's "not food" clause is not applied to it.

**Giraffe cell.** The taxonomy defines Resting as lying or sitting. Sonnet 5 and Haiku 4.5 label standing giraffes Resting anyway: 42% and 64% of their Resting labels on gold windows describe a standing animal, against 4% and 5% for GPT-5.6 and Opus 5. That is a misapplication of the written definition, and it accounts for most of their giraffe cell. GPT-5.6 mostly follows the definition and, finding no category for a standing, largely stationary animal, labels it Uncertain (16 windows, against 9 labelled Resting), with notes such as "Giraffe remains standing stationary; does not match defined resting posture". Sonnet's notes go further and explicitly deny feeding in 53 of 95 cell rows. The humans coded these windows as Feeding, presumably because a standing giraffe with its head in browse is feeding, but no annotator rationale was recorded and the notes never mention foliage, so whether the giraffe was browsing, ruminating or standing at rest cannot be settled from the released data.

**Panda cell.** Pandas eat sitting or lying, and the taxonomy gives no precedence between Resting and Feeding. The humans coded 89 panda windows Resting on which at least one model's note mentions bamboo, chewing or food in 68 cases ("Panda on tree stump with green bamboo bits in mouth, chewing"; "Panda sitting in water, mouth on bamboo plant, eating"). The three Claude models label many of these Feeding; GPT-5.6, whose notes rarely mention food on those windows, follows the humans and scores 0.84 on pandas. The high panda accuracy of the best model therefore partly reflects agreement with the humans on a boundary the humans resolved by posture rather than by the definition of Feeding, and the panda label proportions reported below (3% Feeding) should be read with that in mind.

## The human labels at the boundaries

The mechanism claims above rest on the human labels at exactly the contested cells, and the released data show those labels were not applied consistently there. In the largest elephant video the same ball and the same box are coded Feeding in most windows and ObjectInteraction in adjacent ones, with near-identical model descriptions (Table 11), and the same object is where the human disagreements in that video fall. In the giraffe videos both annotators coded six windows Resting on which every model's note describes a standing animal and none describes a lying or sitting one, against the written definition they were using. A written precedence rule (food at the mouth outranks posture; a food-containing device is Feeding while food is being extracted) and a standing-rest category would have removed most of this ambiguity, and any application of this taxonomy should add them before annotation.

Table 11. Consecutive windows in video V6, both annotators' consensus label and GPT-5.6's run-1 note.

| Window | Gold | GPT-5.6 note |
|---|---|---|
| t044300-t044310 | Feeding | Elephant repeatedly touches enclosure objects with its trunk while remaining stationary. |
| t044310-t044320 | Feeding | Elephant remains stationary while touching and manipulating a ball with its trunk. |
| t044320-t044330 | Feeding | Elephant remains stationary while repeatedly touching the ball with its trunk. |
| t044330-t044340 | Feeding | Stationary elephant touches and manipulates a ball with its trunk. |
| t044340-t044350 | Feeding | Elephant repeatedly touches and manipulates an enclosure ball with its trunk. |
| t044400-t044410 | ObjectInteraction | Elephant repeatedly reaches toward and touches the log with its trunk. |
| t044410-t044420 | ObjectInteraction | Elephant remains stationary while repeatedly touching a large ball with its trunk. |
| t044420-t044430 | Feeding | Elephant remains stationary while touching and manipulating a ball with its trunk. |
| t044430-t044440 | Feeding | Elephant remains stationary while manipulating an enclosure ball with its trunk. |
| t044440-t044450 | Feeding | Elephant remains stationary while touching and manipulating a ball with its trunk. |
| t044450-t044500 | Feeding | Elephant repeatedly manipulates an enclosure ball with its trunk. |
| t050400-t050410 | ObjectInteraction | Adult repeatedly positions trunk against or inside the concrete enclosure object. |
| t050410-t050420 | ObjectInteraction | Adult elephant repeatedly manipulates and tips the box with its trunk. |
| t050420-t050430 | Feeding | Adult maintains direct trunk and head contact with the smaller elephant. |
| t050430-t050440 | Feeding | Adult maintains direct trunk contact with the juvenile for most frames. |
| t050440-t050450 | Feeding | Focal elephant repeatedly touches and explores the concrete box with its trunk. |
| t050510-t050520 | ObjectInteraction | Elephant repeatedly touches and manipulates the box with its trunk. |
| t050520-t050530 | ObjectInteraction | Elephant keeps its trunk inserted into the box. |
| t050530-t050540 | Feeding | Elephant repeatedly places its trunk into the enclosure box. |
| t050540-t050550 | Feeding | Elephant remains stationary while repeatedly touching the enclosure box with its trunk. |

As a sensitivity, Table 12 re-scores the benchmark with Feeding and ObjectInteraction merged, the only merge the two classes' definitions permit without a food rule. Every model gains and the prior gains too; no model exceeds the prior, and Haiku 4.5 remains below it.

Table 12. Benchmark with Feeding and ObjectInteraction merged. The prior scores 0.796 accuracy and 0.430 four-class macro-F1 under the merge.

| Model | Accuracy | Macro-F1 (4 classes) | Accuracy minus prior [95% CI] |
|---|---|---|---|
| GPT-5.6 | 0.787 | 0.790 | -0.009 [-0.116, +0.108] |
| Claude Opus 5 | 0.696 | 0.699 | -0.100 [-0.243, +0.035] |
| Claude Sonnet 5 | 0.683 | 0.712 | -0.113 [-0.238, +0.012] |
| Claude Haiku 4.5 | 0.451 | 0.471 | -0.345 [-0.543, -0.169] |

## Re-deriving the label from the note

If a disagreement arose in mapping a correctly described scene to the taxonomy, a reader given the same description and the same taxonomy might reach a different label. Table 13 tests this.

Table 13. Arm A: labels re-derived from the note alone by a Claude Opus 5 reader. Sufficiency is per-annotation; agreement kappa is between the writer's and reader's majority labels over all 348 windows; kappa vs A1 is each against annotator 1; accuracy is on Consensus-319 with the paired video-bootstrap difference.

| Model | Sufficiency | Writer-reader kappa | Kappa vs A1, writer | Kappa vs A1, reader | Accuracy, original | Accuracy, reader (difference [95% CI]) |
|---|---|---|---|---|---|---|
| GPT-5.6 | 0.967 | 0.953 | 0.530 | 0.524 | 0.639 | 0.639 (+0.000 [+0.000, +0.000]) |
| Claude Opus 5 | 0.946 | 0.937 | 0.413 | 0.417 | 0.561 | 0.571 (+0.009 [+0.000, +0.024]) |
| Claude Sonnet 5 | 0.944 | 0.956 | 0.388 | 0.386 | 0.545 | 0.542 (-0.003 [-0.013, +0.007]) |
| Claude Haiku 4.5 | 0.980 | 0.977 | 0.100 | 0.104 | 0.295 | 0.295 (+0.000 [-0.009, +0.009]) |

The reader reproduces the writer's label on 94% to 98% of annotations (pooled 95% CI [0.939, 0.977]). Sufficiency is 0.979 on notes that contain a lexical marker of the writer's own label and 0.894 on those that do not (77% of notes contain one), and it is lowest for Uncertain (0.722), which the reader tends to turn into Resting. Haiku 4.5's notes are the most sufficient and its labels the least accurate, which is the clearest illustration that sufficiency measures how declarative the note is, not whether it captured the right evidence. Because the note is generated after the label in the response schema, a high value is expected and does not show that the note is faithful to what drove the label. What the number does establish is that re-deriving the label from the description does not repair it: arm A moves accuracy by at most 0.009, and the reader's kappa against annotator 1 equals the writer's.

Table 14 gives arm C, in which the reader also received the husbandry paragraph.

Table 14. Arm C: labels re-derived with the husbandry paragraph. Agreement is per-annotation writer-reader agreement; the elephant cell, ObjectInteraction recall and Uncertain rate (Uncertain only, unlike Table 1's Declined, which also counts OutOfFrame) are before and after; the last three columns are the arm-C reader minus the species prior, paired, with percentile intervals only (descriptive).

| Model | Writer-reader agreement | Accuracy (difference [95% CI]) | Elephant cell | ObjInt recall | Uncertain rate | vs prior: accuracy | vs prior: macro-F1 | vs prior: kappa |
|---|---|---|---|---|---|---|---|---|
| GPT-5.6 | 0.814 | 0.730 (+0.091 [-0.016, +0.224]) | 43 to 5 | 0.93 to 0.50 | 0.072 to 0.119 | -0.022 [-0.157, +0.138] | +0.376 [+0.105, +0.478] | +0.055 [-0.137, +0.308] |
| Claude Opus 5 | 0.854 | 0.627 (+0.066 [-0.006, +0.162]) | 36 to 9 | 0.43 to 0.07 | 0.028 to 0.085 | -0.125 [-0.268, +0.025] | +0.237 [+0.006, +0.292] | -0.099 [-0.312, +0.128] |
| Claude Sonnet 5 | 0.754 | 0.589 (+0.044 [-0.042, +0.143]) | 41 to 16 | 0.71 to 0.50 | 0.003 to 0.166 | -0.163 [-0.302, -0.012] | +0.300 [+0.030, +0.357] | -0.123 [-0.319, +0.113] |
| Claude Haiku 4.5 | 0.737 | 0.342 (+0.047 [-0.034, +0.143]) | 33 to 21 | 0.29 to 0.14 | 0.000 to 0.172 | -0.411 [-0.593, -0.217] | +0.041 [-0.161, +0.121] | -0.413 [-0.675, -0.107] |

The feeder clause does what it says: the elephant cell falls from 43 to 5 windows for GPT-5.6 and similarly elsewhere, and accuracy rises by +0.044 to +0.091, with no interval excluding zero because the gain sits in two elephant videos. It also reassigns every true ObjectInteraction feeder window: on the GPT-5.6 elephant notes that name a ball, barrel, box or fixture, arm C sends 154 of 155 gold-Feeding rows to Feeding and all 19 gold-ObjectInteraction rows to Feeding as well (Figure 2). This is by construction: the clause says such devices "most often" deliver food, and the notes for the two groups are the same sentence, so no rule applied to the note can separate them. The posture clause is likewise by construction: told to prefer Uncertain over Resting for standing animals, the reader moved standing-animal Resting and Locomotion labels to Uncertain, raising the Uncertain rate to 0.085 to 0.172, and it did not reach the giraffe windows the humans called Feeding because the notes never mention foliage. Against the species prior, the arm-C reader is above it on five-class macro-F1 and, for GPT-5.6, on kappa, and still below it on accuracy.

![Figure 2. The elephant boundary cell (left) and ObjectInteraction recall (right) for the original label, the label re-derived from the note alone (arm A), and the label re-derived with husbandry text (arm C).](figures/fig3_relabel.png)

We stress what this experiment does and does not test. It tests whether domain knowledge applied to the model's description, at the label-mapping stage, resolves the disagreement. It does not test whether a different prompt to the vision model, for example one that asks whether food is visible at the mouth or in the device before labelling, would change what the model reports. That is the natural next experiment and it is a prompt change.

## Consequence for behaviour-label proportions

A zoo does not consume window labels; it consumes the time budget they aggregate to. Because windows here were selected for behaviour coverage, the proportions below are behaviour-label proportions in sampled windows, not activity budgets, and the question they answer is whether a model reproduces the proportions a human produces on the same windows. Figure 3 shows species-level proportions, Table 15 the per-video total variation distance from annotator 1, and Table 16 the species-level distances.

![Figure 3. Behaviour-label proportions in sampled windows, by species, for both annotators and the four models. GPT-5.6 reports elephants as 48% ObjectInteraction where the humans have 12%, and giraffes as 30% Uncertain where the humans have 5%.](figures/fig2_budgets.png)

Table 15. Per-video total variation distance of each rater's label proportions from annotator 1's, mean over 14 videos with a t-interval on the per-video values; over seven labels, and over the five substantive labels renormalised. Also the mean distance from annotator 2, the mean under the Feeding + ObjectInteraction merge, the paired per-video difference from annotator 2's distance, and the number of videos in which the model is closer to annotator 1 than annotator 2 is.

| Rater | TVD, 7 labels [95% CI] | TVD, 5 labels [95% CI] | TVD from Ann. 2 | TVD, merged | Paired minus Ann. 2 [95% CI] | Videos closer |
|---|---|---|---|---|---|---|
| Annotator 2 | 0.029 [0.003, 0.054] | 0.026 [0.001, 0.050] | 0.000 | 0.026 | reference | |
| GPT-5.6 | 0.298 [0.150, 0.445] | 0.286 [0.134, 0.439] | 0.307 | 0.184 | +0.269 [+0.124, +0.414] | 0 / 14 |
| Claude Opus 5 | 0.376 [0.231, 0.521] | 0.381 [0.225, 0.538] | 0.373 | 0.268 | +0.347 [+0.201, +0.494] | 0 / 14 |
| Claude Sonnet 5 | 0.378 [0.242, 0.514] | 0.392 [0.245, 0.538] | 0.386 | 0.285 | +0.349 [+0.215, +0.483] | 0 / 14 |
| Claude Haiku 4.5 | 0.644 [0.491, 0.797] | 0.643 [0.493, 0.792] | 0.655 | 0.527 | +0.615 [+0.460, +0.771] | 0 / 14 |

Table 16. Species-level distance of label proportions (TVD, 7 labels) from annotator 1.

| Rater | Elephants | Giraffes | Pandas |
|---|---|---|---|
| Annotator 2 | 0.053 | 0.021 | 0.008 |
| GPT-5.6 | 0.417 | 0.354 | 0.117 |
| Claude Opus 5 | 0.265 | 0.365 | 0.300 |
| Claude Sonnet 5 | 0.333 | 0.354 | 0.317 |
| Claude Haiku 4.5 | 0.470 | 0.802 | 0.517 |

The best model's proportions are +0.269 further from annotator 1 than annotator 2's are, with a paired interval well away from zero, and in no video is it closer. The result is unchanged when Uncertain and OutOfFrame are dropped and the proportions renormalised, and it shrinks but does not close under the Feeding + ObjectInteraction merge. Clustering by camera source rather than by video (8 clusters; see the statistical analysis section) gives a paired difference of +0.343 [+0.142, +0.545]. At the species level the distance is smallest for pandas, where model and human agree on a Resting-heavy set of proportions that the section on human labels at the boundaries suggests is itself contestable.

## Calibration

Self-reported confidence is poorly calibrated (Table 17). GPT-5.6 reports a mean confidence of 0.893 at an accuracy of 0.630; Opus 5 and Sonnet 5 are less overconfident and their confidence ranks correctness somewhat better; Haiku 4.5 reports 0.860 at 0.294. Table 18 gives accuracy against coverage at confidence thresholds: for GPT-5.6, accepting only windows above 0.9 confidence keeps 58% of windows at 0.763 accuracy, with an interval that neither reaches a usable operating point nor excludes one; the data cannot support an automatic-acceptance tier and cannot rule one out.

Table 17. Calibration of self-reported confidence on Consensus-319, per-run annotations.

| Model | Mean confidence | Accuracy | ECE | AUROC |
|---|---|---|---|---|
| GPT-5.6 | 0.893 | 0.630 | 0.263 | 0.665 |
| Claude Opus 5 | 0.721 | 0.561 | 0.169 | 0.714 |
| Claude Sonnet 5 | 0.737 | 0.546 | 0.194 | 0.738 |
| Claude Haiku 4.5 | 0.860 | 0.294 | 0.566 | 0.570 |

Table 18. Accuracy against coverage at self-reported confidence thresholds (mean confidence over runs, majority label), with video-bootstrap intervals.

| Model | Threshold | Coverage | Accuracy of accepted [95% CI] |
|---|---|---|---|
| GPT-5.6 | 0.00 | 1.000 | 0.639 [0.483, 0.782] |
| GPT-5.6 | 0.70 | 0.940 | 0.653 [0.490, 0.799] |
| GPT-5.6 | 0.80 | 0.828 | 0.701 [0.521, 0.854] |
| GPT-5.6 | 0.90 | 0.583 | 0.763 [0.558, 0.947] |
| GPT-5.6 | 0.95 | 0.433 | 0.768 [0.523, 0.991] |
| Claude Opus 5 | 0.00 | 1.000 | 0.561 [0.415, 0.723] |
| Claude Opus 5 | 0.70 | 0.624 | 0.688 [0.486, 0.874] |
| Claude Opus 5 | 0.80 | 0.376 | 0.758 [0.484, 0.969] |
| Claude Opus 5 | 0.90 | 0.122 | 0.872 [0.583, 1.000] |
| Claude Opus 5 | 0.95 | 0.000 | too few windows |
| Claude Sonnet 5 | 0.00 | 1.000 | 0.545 [0.412, 0.694] |
| Claude Sonnet 5 | 0.70 | 0.583 | 0.699 [0.500, 0.891] |
| Claude Sonnet 5 | 0.80 | 0.342 | 0.716 [0.402, 0.942] |
| Claude Sonnet 5 | 0.90 | 0.191 | 0.869 [0.593, 0.979] |
| Claude Sonnet 5 | 0.95 | 0.003 | too few windows |
| Claude Haiku 4.5 | 0.00 | 1.000 | 0.295 [0.174, 0.439] |
| Claude Haiku 4.5 | 0.70 | 1.000 | 0.295 [0.174, 0.439] |
| Claude Haiku 4.5 | 0.80 | 0.928 | 0.297 [0.167, 0.451] |
| Claude Haiku 4.5 | 0.90 | 0.182 | 0.328 [0.135, 0.697] |
| Claude Haiku 4.5 | 0.95 | 0.000 | too few windows |

## Supplementary results

An earlier prompt version lacking the focal-animal rule, the "not food" clause and the behavioural definition of Uncertain changed accuracy by -0.028 [-0.074, +0.011] on GPT-5.6 and +0.000 [-0.023, +0.027] on Opus 5; this is one rewording that did not help, not evidence that none can. A majority vote across the four models scores 0.580, below the best single model. Smoothing each label by the mode over its neighbouring windows moves GPT-5.6 from 0.639 to 0.646. Kappa among the three higher-accuracy models averages 0.574 and between those models and the humans 0.441, but the video-bootstrap interval on that difference ([-0.043, +0.307]) includes zero and we do not claim it; the full matrix is Table S3. Per-run accuracy minus prior for GPT-5.6 is -0.113, -0.116, -0.138 across the three runs.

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

# Discussion

**Report the covariate baseline, on the metric that matters.** On any corpus where class prevalence tracks an observable covariate such as species, an accuracy figure partly measures the corpus. Here a lookup table with no access to pixels was above every model on accuracy and on kappa, and the one metric on which a model was separated from it, macro-F1, depends on the interval method and on two thinly sampled classes. We suggest that LLM-versus-human annotation studies in animal behaviour report the strongest trivially computable covariate predictor alongside the model, on every metric they report.

**Read the descriptions cell by cell.** The re-labelling experiment is cheap, needs no video, and its main value turned out to be diagnostic rather than corrective. That the label is recoverable from the note does not show the note is faithful, and we do not claim it; but the notes, read in the cells where the models fail, suggest three patterns that an accuracy figure cannot, each of which would need an independent audit of the footage to confirm: a description that lacks the deciding feature (the feeder ball for three models), a description that contains it while the taxonomy is misapplied (Opus 5's feeder notes; standing animals labelled Resting by Sonnet and Haiku), and a human label that was itself set by an unwritten rule (sitting pandas; the same ball coded both ways). Each calls for a different remedy: a change in input or in what the model is asked to attend to for the first; a prompt or taxonomy clarification for the second, which the posture clause shows text can enforce; and a written precedence rule and a standing-rest category for the third, before any further annotation.

**Domain knowledge at the mapping stage does not close the elephant cell.** The feeder clause is exactly what a practitioner would try, and it half works, converting one error into another because the description carries no information about whether food was present. Whether the vision model could report that feature if asked is untested here. The five-still input is a further confound: food dispensing and chewing are motion cues, and the humans watched motion. The cells did not shrink from one still to five, which is weak evidence that more of the same input does not help, but a native-video model or a human labelling from the same five stills would settle whether the information is in the input at all.

**Proportions, not windows.** Per-video label proportions 0.298 from a human's, against 0.029 between two humans, are not a usable instrument for the species and categories where the boundary cells fall. On this evidence, and for this taxonomy, the best model recovers locomotion and lying rest at recalls of 0.79 and 0.77, which is usable only with review, and it cannot be relied on for feeder use in elephants, for standing giraffes, or for any welfare-relevant category, none of which the taxonomy contains. A practical workflow would use three stills, the majority of three runs, and route to a keeper every window the model declined or whose note names an enclosure object or reports no defined behaviour. Measured on this corpus for GPT-5.6, that rule routes 60% of consensus windows, catches 93 of the model's 115 errors and leaves 22 in the unrouted windows, whose accuracy is 0.829 (Table S8); the elephant and giraffe Feeding windows where the boundary cells fall are 47% of the consensus set. Species-specific categories for feeder use, standing rest and rumination should be added to the taxonomy before any further annotation.

**Stability and cost.** The models are self-consistent across runs and the more accurate ones are not the more stable ones. Three stills cost a third less than five with no measured loss, a provisional trade-off given that the interval does not establish equivalence. At 5 to 40 USD per thousand windows the models are cheap relative to human time, which we did not measure and do not compare.

# Limitations

The corpus is 14 webcam recordings of three large, diurnal, high-contrast species, and every interval in the paper is wide because of it; per-species and per-video results are descriptions of these videos. Two classes come from one and two videos and support no inference; the one metric on which a model beat the prior depends on them. The gold standard is one author with volunteer zoo-education experience and one untrained second annotator, working independently from written instructions that consisted of the label definitions and a focal-animal rule; neither is a credentialed ethologist, the instructions lacked precedence and feeder rules, and the released labels show inconsistency at exactly the contested boundaries; an expert adjudication of those windows, and a record of what the annotators used, are the natural next steps and were not done. The models saw five still frames, not video, so "what the model perceived" and "what the input contained" cannot be separated here. The models also re-selected the focal animal in every window while the humans held one focal individual per source clip, so some disagreement in multi-animal scenes may be focal mismatch rather than mislabelling. The re-labelling reader is one model, is also one of the writers, and read at low reasoning effort; the husbandry paragraph combined a feeder clause and a posture clause whose effects are inferred from the notes rather than separated by design. No prompt to the vision model other than the two reported was tested. Models were queried by alias rather than pinned snapshot, ten days apart for the writers and the reader, and will not be reproducible in future. The 14 videos come from about 8 cameras, and the camera-clustered intervals are wider still; the note-content coding is rule-based and was not checked by a second coder; the consensus reference set excludes the human disagreements, which fall disproportionately at the boundary under study, and Table S5 therefore also scores all 348 windows against each annotator. With so few clusters all intervals are approximate; we report the pooled estimand under three interval methods and a separate video-level analysis, and treat as established only what survives all of them.

# Conclusion

Zero-shot multimodal LLMs label zoo webcam footage consistently and cheaply, and on this corpus no model's accuracy or kappa exceeded knowing the species, and one model's was below it. Most of their disagreement with two human observers sits in three species-specific boundaries. Reading the models' own descriptions of those windows, and re-deriving labels from them, suggests three candidate explanations: a description that misses the deciding feature, a taxonomy applied against its own definition, and a human label set by an unwritten rule. Domain knowledge applied to the description addresses only the second. The descriptions are a cheap diagnostic, and they point at the input, the prompt and the annotation protocol in different cells; confirming any of the three requires an independent audit of the footage that this study did not do.

# Data and code availability

The video manifest, both annotators' labels, all 8352 model annotations with confidence and notes, all re-labelled outputs, the prompts, the inference and re-labelling scripts, and the single script that regenerates every number in this paper are released at https://github.com/SrimanRatnapu/llm-ethogram-evaluation, together with a per-video provenance table (Table S4), the annotation instructions as given in Methods, and the note-coding rules (Table S7). Raw video is not redistributed, and three of the 14 source videos were no longer available online at the time of writing, which is why the released labels and notes, not the footage, are the durable artefact.

# References

::: {#refs}
:::
