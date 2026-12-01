# Candidate journals and estimated acceptance probability

Estimates are subjective, for the Level 2 paper as written (`paper/level2/main.pdf`), assuming
a competent response to one round of major revision and no new data. They reflect fit of scope,
the journal's tolerance for a 14-video corpus, and how each journal's typical reviewers would
weigh the covariate-baseline and note-relabelling results.

| Journal | Fit | Main risk | Est. P(accept) |
|---|---|---|---|
| Animals (MDPI) | Strong. Publishes applied animal-behaviour and welfare methods, including the closest comparable paper on ethogram definitions in multimodal LLMs. Accepts small, well-analysed corpora. | Reviewers may ask for expert annotators or more videos; MDPI reviewers often accept a clear limitations section. | 0.60 |
| PLOS ONE | Good. Criterion is technical soundness, not novelty or impact; the clustered inference and released code fit the reviewing culture. | Slow; a reviewer may still object to 14 clusters. | 0.55 |
| Journal of Zoo and Aquarium Research (JZAR) | Good. Zoo-practice audience, welcomes methods evaluations on captive species; the activity-budget result speaks directly to them. | Small readership; may want the practical recommendation sharpened and a keeper-side validation. | 0.50 |
| Ecological Informatics | Good. Computational methods for behaviour and monitoring; the covariate baseline and relabel diagnostic are methods contributions. | Reviewers may want a supervised or fine-tuned comparator. | 0.45 |
| Zoo Biology | Moderate. Right audience, but the journal prefers zoo-collection data with institutional involvement; public YouTube footage without institution names is a weakness there. | Provenance of footage; annotator credentials. | 0.35 |
| Scientific Reports | Moderate. Broad scope, but the reviewer pool for animal-behaviour AI is thin and the small corpus will draw a "preliminary" verdict from some. | Corpus size; novelty framing. | 0.35 |
| Applied Animal Behaviour Science | Moderate to low. Core ethology journal; expects credentialed observers and a validated ethogram, and the taxonomy's known gaps (standing rest, no stereotypy) will be raised. | Taxonomy quality; annotator expertise. | 0.30 |
| Journal of Applied Animal Welfare Science | Moderate to low. Welfare framing is explicitly disclaimed in the paper. | Scope. | 0.25 |
| Methods in Ecology and Evolution | Low. The most relevant venue by content (Dussert et al. 2025), but MEE expects general methods with larger validation; 14 videos of three zoo species will be judged too narrow. | Generality; corpus size. | 0.20 |
| Behavioural Processes | Low to moderate. Would accept the reliability framing but the AI-evaluation content is outside its centre. | Scope. | 0.25 |

Recommended order of submission: Animals, then PLOS ONE, then JZAR. The reviewer panel below is
built for the first three plus Ecological Informatics, because those are the venues where the
paper's actual reviewers would come from.

# After the reviewer panel (two rounds)

| Journal | Before review | After revision (panel estimate) |
|---|---|---|
| Animals (MDPI) | 0.60 | 0.75 |
| PLOS ONE | 0.55 | 0.75 to 0.80 |
| JZAR | 0.50 | 0.55 |
| Ecological Informatics | 0.45 | about 0.50 (round-1 reviewer asked for a supervised or native-video comparator, which was not added) |

The estimates assume the bracketed annotation-protocol note is filled in and does not change
the reported human reliability. Recommended order remains Animals, then PLOS ONE, then JZAR.

# After the author supplied annotator and provenance facts

| Journal | Estimate |
|---|---|
| Animals (MDPI) | 0.70 |
| PLOS ONE | 0.75 |
| JZAR | 0.60 |
| Ecological Informatics | 0.50 |
| Zoo Biology | 0.45 |

Provenance turned out to be institution-operated webcams, which helps every zoo-facing venue.
The author-as-annotator-1 with an untrained annotator 2, disclosed and independent, costs a
little at Animals and nothing at PLOS ONE. Recommended order: Animals, PLOS ONE, JZAR.

# After the external review and the round-3 revisions

| Journal | Estimate without new annotation | With expert boundary adjudication and a human-on-stills control |
|---|---|---|
| Animals (MDPI) | 0.45 to 0.55 | 0.60 to 0.70 |
| PLOS ONE | about 0.60 | about 0.70 |
| JZAR | about 0.45 | about 0.60 |
| Ecological Informatics | about 0.40 | about 0.50 |

The earlier 0.70 for Animals was too high: an independent review found ten factual errors my
panel had missed, and the camera-clustering point had not been considered. Recommended order
remains Animals, then PLOS ONE.

# Decision

The author chose to post to arXiv only (submitted 2026-12-01, primary cs.CV) and not to
submit to a journal at this time.
