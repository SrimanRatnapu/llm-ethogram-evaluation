# Your Ethogram Is Confounded With Your Model

Code, data and paper for **"Your Ethogram Is Confounded With Your Model: Corpus Structure and
Taxonomic Operationalization in LLM–Human Behavior Annotation."**

The paper is in [`paper/main.pdf`](paper/main.pdf).

## The short version

We benchmarked four multimodal LLMs against a two-annotator human gold standard (κ = 0.937)
on 348 ten-second windows of public zoo footage, and found three things:

1. **A constant per-species lookup table beats every model on accuracy.** It maps
   elephant→Feeding, giraffe→Feeding, panda→Resting, examines no pixels, scores **0.752**
   against the best model's **0.639**. Only macro-F1 separates the models from it
   (+0.317, 95% CI [+0.073, +0.448]) — because the prior cannot express rare behaviors at all.
2. **21–41% of *every* model's errors fall in one confusion cell**, across two providers,
   three capability tiers, two prompts and three frame densities: `Feeding` read as
   `ObjectInteraction`. It is concentrated in elephants (0.551 of elephant `Feeding` windows,
   versus 0.055 giraffe and 0.000 panda).
3. **Writing the disambiguating rule into the prompt does not fix it.** Prompt v2 states
   "objects that are not food"; v1 does not. The confusion was unchanged (43→47 errors on
   GPT-5.6; Opus 5 got an *identical* number of windows right under both).

The failure is not that the taxonomy was vague. The models' own `notes` show them correctly
perceiving an elephant manipulating a large ball and calling it a toy — when it is a feeder.
That is a domain-knowledge gap, not a specification gap.

## Reproducing the paper

Everything in the paper — every table, the figure, and each number in the prose — regenerates
from the released CSVs. No API calls, no video, about a minute.

```bash
pip install -r requirements.txt
python3 scripts/paper_numbers.py    # CSVs      -> data/paper_numbers.json
python3 scripts/make_paper.py       # JSON      -> paper/main.tex
python3 scripts/make_figure.py      # JSON      -> paper/figures/
python3 scripts/verify_paper.py     # audits every number in main.tex against the JSON
tectonic -X compile paper/main.tex --outdir paper
```

`main.tex` is **generated**, not hand-edited — edit `scripts/make_paper.py` instead, or your
changes will be overwritten on the next run.

### Why it is built this way

No number in the paper is typed by hand. `paper_numbers.py` is the single source of truth,
`make_paper.py` injects values into the LaTeX, and `verify_paper.py` scrapes every numeric
token back out and asserts it traces to the JSON. This caught four real errors during writing,
including a comparison mislabeled as a within-model contrast when it was measured against a
different model.

## Re-running the models (costs money)

```bash
cp .env.example .env      # add your keys; .env is gitignored
python3 scripts/download_subclips.py            # rebuild clips/ from data/video_manifest.csv
python3 scripts/label_clips_multimodel.py \
        --model gpt-5.6 --prompt prompts/prompt_v2.txt \
        --frames 5 --workers 12 --repeat 3
```

The runner is resumable (keyed on `filename#run`), aborts immediately on billing/quota errors
rather than retrying, and writes per-window cost. The full 8-condition grid cost **$141.59**.

## Layout

```
paper/      main.tex (generated), main.pdf, figures/
scripts/    current pipeline — inference runner, analysis, paper generation
data/       both annotators' labels, 8,352 model annotations, video manifest
prompts/    prompt_v1.txt and prompt_v2.txt (both needed; v1 is the natural experiment)
legacy/     superseded GPT-4o scripts, kept for provenance — see legacy/README.md
```

Scripts resolve paths relative to the repository root, so they work from this layout or from a
flat directory with the data alongside them.

## Statistical note

The 348 windows come from only 14 source videos, in runs of consecutive clips. The lag-1
same-label probability is 0.807 and the design effect is 7.6, so the effective sample size is
about 42, not 348. **Every interval in the paper resamples whole videos, never windows.**
Marginal accuracies in this design have ~0.30-wide intervals and cannot rank models; all model
comparisons are paired within-window, with Holm adjustment.

If you reuse this data, do not compute window-level confidence intervals.

## Known limitations

Two annotators, neither a credentialed ethologist. The taxonomy has no precedence hierarchy,
defines `Resting` as "lying or sitting" (excluding standing rest, normal for giraffes), and has
no stereotypy category — so it cannot support welfare inference. `Social` (n=12) comes from a
single video and `ObjectInteraction` (n=14) from two; **no per-class conclusion should be drawn
from either**. Models were queried by provider alias, not pinned snapshot, on 2026-08-31 and
2026-09-01. Section 9 of the paper is fuller.

## License

MIT for code (see `LICENSE`). Annotations are released under CC BY 4.0. Source video is not
redistributed and remains the property of its respective uploaders.
