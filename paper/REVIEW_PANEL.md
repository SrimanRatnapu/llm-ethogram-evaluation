# Reviewer panel, round 1, and disposition

Four simulated reviewers, each modelled on the referee pool of a target journal, reviewed the
first build of the Level 2 paper. All four recommended major revision. Their blocking issues
converged; the table gives each issue, which reviewers raised it, and what was done in the
revision (all with existing data).

| # | Blocking issue | Raised by | Disposition |
|---|---|---|---|
| 1 | "Not misapplying the taxonomy" was false for two models: Sonnet 5 and Haiku 4.5 label standing giraffes Resting against the written definition (42% and 64% of their Resting labels describe a standing animal); Opus 5 names feeders in 28 of 108 elephant-cell notes and still labels ObjectInteraction. | Animals, EcoInf, JZAR | Giraffe cell split into Uncertain / Resting / Locomotion (Table 9); standing-labelled-Resting counts per model (Table 10); note-content classification per cell (Table 10); mechanism re-stated model by model as three distinct mechanisms; title and abstract rewritten. |
| 2 | "Not closable with prompt text" was never tested at the vision-model stage; arm C was compared with the prior on accuracy only while the paper recommends macro-F1 and kappa. | Animals, EcoInf, JZAR, PLOS | Claim removed everywhere; arm C reported against the prior on accuracy, macro-F1 and kappa (Table 14); the writer-prompt intervention stated as untested; posture and feeder clause effects presented as by construction. |
| 3 | Annotation protocol undocumented; human disagreements concentrated in the two feeder-elephant videos (10 of 15 elephant, 8 of 15 in two videos); the same ball and box coded Feeding and ObjectInteraction in adjacent windows; "the feature the human used" is an inference. | Animals, JZAR, EcoInf, PLOS | Protocol paragraph added with what is known and a bracketed author-to-confirm note for annotator identity, training, blinding and focal rule; disagreement concentration stated; consecutive-window table (Table 11); inference hedged; new section "The human labels at the boundaries". |
| 4 | Activity-budget interval estimator deduplicated resampled videos and was anti-conservative; B = 1000 where Methods said 3000. | PLOS | Estimator replaced by a t-interval on the 14 per-video values with a bootstrap check; paired per-video model-minus-annotator-2 differences added; substantive-only and merged variants added (Table 15); species-level distances (Table 16); B = 3000 throughout. |
| 5 | Borderline percentile intervals read literally; no Holm across the eight baseline tests; p = 0.0003 is the bootstrap floor. | PLOS | Every paired contrast reported as percentile, BCa, cluster-t and sign-flip (Tables 2, 3); Holm over the eight baseline tests; floor values reported as p < 0.001; claims rewritten (only Haiku is separably below the prior on accuracy; GPT-5.6 above it on macro-F1, marginal on the t-interval). |
| 6 | Five-class macro-F1 advantage depends on two classes from one and two videos; kappa favours the prior and was not reconciled. | PLOS, EcoInf | Three-class macro-F1 added (Table 4; GPT-5.6 still above the prior, +0.158 [+0.053, +0.241]); kappa versus prior added to Table 3 and the abstract. |
| 7 | Pandas "close to solved" is an artefact: 68 of 89 gold-Resting panda windows carry at least one model note describing eating; humans coded sitting-eating pandas Resting. | JZAR | Panda cell added (Table 9, Table 10); "not contested" removed; panda budget flagged; precedence rule recommended. |
| 8 | "Zoo camera footage" misdescribes visitor-posted YouTube video; the manifest identifies institutions; husbandry status of objects unconfirmed. | JZAR, Animals | Title and corpus section reframed; provenance paragraph; videos referred to as V1 to V14 in text and Figure 1; inference about objects stated. |
| 9 | Five stills versus full-motion video confounds "perceptual". | EcoInf, JZAR, Animals | Frame offsets stated; boundary cells reported by frame density (Table 6); "perceived" replaced by "described"; input confound stated in Results, Discussion and Limitations. |
| 10 | Design effect hard-coded; per-species intervals on 4 to 5 clusters; tie rule and per-run sensitivity unstated; LOVO prior vacuous. | PLOS, Animals | Design effect computed per model (Table S1); per-species table reduced to point estimates; tie rule, per-run sensitivity and the LOVO equivalence stated in Methods. |
| 11 | Writer-reader kappa compared with human-human kappa; "not a post-hoc rationalisation" unsupported; sufficiency inflated by label-first schema. | PLOS, EcoInf, Animals | Comparison removed; sufficiency defined in the explainability sense with the faithfulness caveat; stratified by keyword presence and by label; schema order stated. |

Round-1 estimated acceptance probabilities after one revision: Animals 0.55, PLOS ONE 0.65,
JZAR 0.40, Ecological Informatics 0.40. Round 2 (below) checks the revision against the same
blocking list.

# Round 2

Two reviewers re-checked the revision against the round-1 blocking list.

**Statistics (PLOS ONE reviewer).** B1 resolved (corrected budget estimator, paired per-video
differences). B2 resolved; two slips found and fixed (Sonnet's BCa interval misdescribed;
Holm adjustment not enforced monotone). B3 partially: one Conclusion sentence still said
accuracy and kappa were "not distinguishable" from the prior, false for Haiku; fixed. New items,
all fixed: the three-class macro-F1 claim was reported on two methods only and fails the
t-interval and sign-flip test, so it is now reported under all four and stated as not
established; Table 3 mixed a pooled macro-F1 difference with per-video t-intervals on a
different estimand, so it is restructured by metric with the t and sign-flip columns given for
accuracy only and the reason stated; the abstract's macro-F1 sentence now matches the tables
(Opus 5 and Sonnet 5 exceed the prior on BCa only); the kappa rows state why they carry no
per-video interval. Post-fix probability at PLOS ONE: 0.75 to 0.80.

**Domain (Animals and JZAR reviewer).** B1, B2, B4 resolved; B3 and B5 partially. New items,
all fixed except the first: the annotation-protocol paragraph still carries a bracketed note
for annotator identity, training, blinding and focal-animal rule, which only the author can
supply and which bears on the reported kappa; "most errors" replaced by "a third to two thirds"
with the per-model share computed including the panda cell; the abstract's "no food cue at
all" softened to match Table 10; GPT-5.6's giraffe mechanism qualified with its 16 Uncertain
versus 9 Resting; "can be trusted on locomotion and lying rest" replaced by the recalls (0.79,
0.77) and the routed fractions (27% of elephant and giraffe windows routed by the note rule;
47% of gold windows in the boundary categories); the six standing-giraffe windows attributed
to the model notes as evidence. Post-fix probabilities: Animals 0.75, JZAR 0.55, conditional on
the annotation note being filled in and not revealing that the annotators conferred or that
one is the author without disclosure.

# Author facts supplied after round 2, and their effect

Annotator 1 is the author (volunteer Teen Wild Guide, Oakland Zoo; no formal ethological
training); annotator 2 is untrained; they annotated independently from written guidelines.
The footage is from institution-operated public webcams (San Diego Zoo Safari Park, Houston
Zoo via Ozolio, Explore.org Wolong panda cam), not visitor video; three giraffe videos are no
longer online. Both facts are now in the paper (annotation paragraph, provenance paragraph,
Table S4, `data/video_provenance.csv`).

Effect on acceptance. The webcam provenance removes the JZAR reviewer's blocking issue B5 and
restores the "zoo camera footage" framing, which raises JZAR and Zoo Biology. The annotator
facts are a mild negative at behaviour journals (an author-derived gold standard with an
untrained second coder is a standard critique) but are mitigated by independence, written
guidelines, kappa 0.937 between a trained and an untrained coder, and the author's husbandry
familiarity, which supports the feeder-device interpretation. Net: Animals about 0.70, PLOS
ONE about 0.75, JZAR about 0.60, Zoo Biology about 0.45, Ecological Informatics about 0.50.

# Status of author-only items

All resolved. Annotation preceded every model run; the written instructions were the label
definitions and the focal-animal rule, both now quoted in Methods; no separate guidelines
document exists, and the paper says so. The two reference entries that lacked full author
lists (Rodent-Bench; Zhang et al. 2025) have been completed from the arXiv and publisher pages.

# Round 3: independent external LLM review, and disposition

An external review (four specialist agents, run by the author outside this session) estimated
15 to 30% acceptance at Animals as submitted and listed six major risks and ten factual
errors. Every factual error was verified against the built paper and was real; my own panel
had missed all of them. Disposition:

| Item | Disposition |
|---|---|
| Ten factual errors (interval overlap, kappa-versus-accuracy comparison, Table 12 Haiku, arm-C range, Declined definitions, Haiku overconfidence, three-frame equivalence, "functioning models", cost basis, broken sentence) | All fixed in the generator. |
| Estimand mismatch between pooled bootstrap and per-video t-intervals, worst for macro-F1 | Pooled difference declared the primary estimand; per-video mean reported as a separate video-level analysis with its own point estimate beside its interval (Tables 2 to 4); Table 4's incorrect "defined in every video" claim removed (9 of 14 videos lack a class). |
| Fourteen videos are not fourteen independent settings (three San Diego elephant-cam recordings, five Wolong panda-cam recordings, two Houston cams) | Camera-source clustering added (8 clusters) beside every headline interval; stated in Methods and Limitations. |
| "Mechanisms" stronger than evidence | Replaced by "patterns" and "candidate explanations" throughout, with the three caveats the reviewer listed stated in Results; confirmation requires an independent footage audit, stated in Discussion and Conclusion. |
| "Activity budgets" overstates what selected windows measure | Renamed behaviour-label proportions in sampled windows; the human-model comparison is unchanged. |
| Reproducibility statement without repository or commit | Repository URL and build commit inserted; note-coding rules published (Table S7). |
| Secondary analyses requested | Added: all-348 scoring against each annotator (Table S5); exclusion of unavailable videos and compilations (Table S6); confidence coverage curve (Table 18); keeper-routing errors caught and remaining (Table S8). |
| Reference labels not expert-validated; no human-on-stills control | Not addressed; both require new annotation. Stated as the two things that would move acceptance most. |
| Abstract length; superlatives; "Gold-319" | Abstract cut to about 280 words; "cheapest diagnostic available" removed; reference set renamed Consensus-319. |

What moved when the new analyses ran:

- Camera clustering did not uniformly widen intervals, because the largest camera cluster
  (five Wolong panda videos) is homogeneous. Under camera clustering the BCa intervals that
  exclude zero are GPT-5.6, Opus 5 and Sonnet 5 above the prior on five-class macro-F1, and
  Opus 5, Sonnet 5 and Haiku 4.5 below it on accuracy. Sonnet's accuracy deficit, which
  included zero under video-clustered BCa, excludes it under camera clustering.
- GPT-5.6's three-class macro-F1 advantage survives the video bootstrap (BCa [+0.06, +0.25])
  but not the camera-clustered BCa ([-0.11, +0.23]) or the video-level t-interval; it is now
  reported as a pooled finding with both cautions.
- The pooled and per-video estimands differ substantially for macro-F1 (GPT-5.6 +0.317
  pooled versus +0.100 per-video mean) and hardly at all for accuracy.
- The label-proportion gap is unchanged in direction and larger under camera clustering
  (paired +0.34 [+0.14, +0.55], model closer in 0 of 8 cameras).
- Excluding the three unavailable videos and the two compilations leaves every headline
  conclusion in place.
- The keeper-routing rule routes 60% of GPT-5.6's consensus windows, catches 93 of its 115
  errors, and leaves 22 errors in the unrouted windows (accuracy 0.83 there). The earlier
  "27%" figure referred to a narrower rule and is withdrawn.

Revised acceptance estimates after these changes and without new annotation: Animals
0.45 to 0.55, PLOS ONE about 0.60, JZAR about 0.45, Ecological Informatics about 0.40. With
expert adjudication of the boundary windows and a human-on-stills control, add roughly 0.15.
