# Superseded material, kept for provenance

Nothing here is needed to reproduce the current paper in `paper/`.

- `paper_v1/` : the first paper ("Your Ethogram Is Confounded With Your Model") with its
  generator (`make_paper.py`), number source (`paper_numbers.py`, `paper_numbers.json`),
  figure script and verifier. It used the same released labels but a different framing,
  included the prompt-v1 conditions as a natural experiment, and predates the relabel
  experiment and the reviewer panel.
- `planning/` : the three planning documents written between the first paper and the current
  one (`ANALYSIS_OUTLINE.md`, `TIERED_ANALYSIS_PLAN.md`, `CLEAN_ANALYSIS.md`) and the
  exploratory script that produced their preliminary numbers.
- `analyze_ethogram.py`, `ablation_frames.py`, `label_subclips_openai.py` : the original
  single-model GPT-4o pipeline. They join on a `filename` column while the released annotation
  CSVs use `filename/clip_id`, and do not reproduce either paper.
