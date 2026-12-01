# Zero-shot multimodal LLMs as ethogram annotators on zoo webcam footage

Code, data and paper for **"Zero-shot multimodal language models as ethogram annotators on zoo
webcam footage: where they disagree with human observers, and what their own descriptions
reveal."**

The paper is [`paper/main.pdf`](paper/main.pdf) (also `main.md`, `main.tex`, `main.html`).
Journal targets and estimated acceptance are in [`paper/JOURNALS.md`](paper/JOURNALS.md); the
reviewer-panel log with every blocking issue and its disposition is in
[`paper/REVIEW_PANEL.md`](paper/REVIEW_PANEL.md).

## The short version

Four multimodal LLMs (GPT-5.6, Claude Opus 5, Claude Sonnet 5, Claude Haiku 4.5) were
evaluated against two independent human annotators (kappa 0.937) on 348 ten-second windows
from 14 zoo webcam recordings of elephants, giraffes and giant pandas, three runs per model,
with every interval resampling source videos rather than windows.

1. **No model beats a per-species lookup table on accuracy or kappa.** The table maps
   elephants and giraffes to Feeding and pandas to Resting, examines no pixels, and scores
   0.752. Only GPT-5.6 is above it on macro-F1, and only on the bootstrap intervals.
2. **A third to two thirds of each model's errors sit in three species-specific cells:**
   elephants working enrichment feeders labelled ObjectInteraction, standing giraffes
   labelled Uncertain or Resting, and sitting pandas that the models describe as eating and
   the humans coded Resting.
3. **Re-deriving each label from the model's own 15-word note, with no frames, reproduces it
   94 to 98% of the time and changes accuracy by at most 0.01.** Reading the notes cell by cell
   separates three mechanisms: a description that lacks the deciding feature, a taxonomy
   applied against its own definition, and a human label set by an unwritten rule. Husbandry
   knowledge given to the text-only reader empties the elephant cell but reassigns every true
   ObjectInteraction feeder window as well.
4. **Per-video activity budgets from the best model are 0.30 (total variation) from one
   human's, against 0.03 between the two humans**, and closer in 0 of 14 videos.

## Reproducing the paper

Every number in the paper regenerates from the released CSVs. No API calls, no video.

```bash
pip install -r requirements.txt
python3 analysis/clean_analysis.py          # CSVs -> data/clean_analysis.json  (about 25 min: 3000-replicate video bootstraps, BCa)
python3 analysis/make_figures_level2.py     # JSON -> paper/figures/
python3 analysis/make_paper_level2.py       # JSON -> paper/main.{md,tex,html,pdf}
python3 analysis/verify_paper_level2.py     # asserts every number in main.md traces to the JSON
python3 analysis/make_submission.py         # paper/submission/{animals,arxiv}/ packages (see paper/submission/SUBMISSION_GUIDE.md)
```

`main.md` is **generated**; edit `analysis/make_paper_level2.py`, not the paper. The build uses
pandoc (via `pypandoc_binary`) and WeasyPrint for the PDF; install both with
`pip install pypandoc_binary weasyprint`.

## Re-running the models (costs money)

```bash
cp .env.example .env            # add keys; .env is gitignored
python3 scripts/download_subclips.py                     # rebuild clips/ from data/video_manifest.csv
python3 scripts/label_clips_multimodel.py --model gpt-5.6 --prompt prompts/prompt_v2.txt --frames 5 --repeat 3
python3 analysis/relabel_from_notes.py --arm blind       # text-only relabel of every note (also: husbandry)
python3 analysis/eval_relabel.py                         # scores the relabel arms
```

The eight-condition inference grid cost about 142 USD; the three relabel arms about 105 USD.
Three of the fourteen source videos were no longer online on 2026-09-10
(`data/video_provenance.csv`), so the released labels and notes, not the footage, are the
durable artefact.

## Layout

```
paper/        main.{md,tex,html,pdf}, figures/, refs.bib, JOURNALS.md, REVIEW_PANEL.md,
              submission/ (Animals and arXiv packages, MDPI templates, submission guide)
analysis/     clean_analysis.py (every number), paper and figure generators, verifier,
              relabel_from_notes.py and eval_relabel.py (text-only relabel experiment)
scripts/      inference runner, clip downloader, shared loaders and the video bootstrap
data/         both annotators' labels, 8,352 model annotations, 19,620 relabels,
              video manifest and provenance, clean_analysis.json
prompts/      prompt_v1.txt and prompt_v2.txt
legacy/       superseded material: the first paper and its pipeline (paper_v1/), the
              planning documents that led to the current analysis (planning/), and the
              original single-model GPT-4o scripts
```

## Statistical note

The 348 windows come from 14 source videos in runs of consecutive clips. The design effect is
7 to 9 and the effective sample about 36 to 47 windows. Every interval resamples whole videos;
every model comparison is paired; the headline contrasts are reported under percentile, BCa,
cluster-t and sign-flip methods, and only what survives all of them is stated as established.
If you reuse this data, do not compute window-level intervals.

## Known limitations

The gold standard is one author with volunteer zoo-education experience and one untrained
second annotator, working independently from the label definitions and a focal-animal rule;
neither is a credentialed ethologist. The taxonomy has no precedence rule, no standing-rest
or rumination category, and no stereotypy category, so it supports no welfare inference.
Social (n = 12) comes from one video and ObjectInteraction (n = 14) from two; no per-class
conclusion should be drawn from either. The models saw five still frames, not video. Models
were queried by provider alias, not pinned snapshot. The paper's Limitations section is fuller.

## Citation

Preprint: arXiv identifier to be added once announced.

## License

MIT for code (see `LICENSE`). Annotations are released under CC BY 4.0. Source video is not
redistributed and remains the property of its publishers.
