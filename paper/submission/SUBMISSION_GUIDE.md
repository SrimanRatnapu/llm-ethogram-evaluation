# Submission guide: Animals (MDPI) and arXiv

**Status (2026-12-01):** submitted to arXiv as submit/8455343 (primary cs.CV), on hold for
moderation at the time of writing. The Animals package was prepared but the author decided
not to submit to a journal; it is kept in case that changes.

Built by `analysis/make_submission.py` from `paper/main.md`. Rebuild both packages with
`python3 analysis/make_submission.py` after any change to the paper.

## Can it be submitted in the next hour?

Checked on 2026-12-01 at 06:10 UTC (01:10 Eastern): `arxiv.org`, `arxiv.org/submit`,
`susy.mdpi.com` and the Animals instructions page all answered normally.

**arXiv: yes, mechanically.** The form takes 15 to 30 minutes. Requirements and timing:

- An arXiv account. A new account submitting to q-bio.QM for the first time may be asked for
  an endorsement; an institutional e-mail address (ucsc.edu) usually satisfies this
  automatically, a gmail address usually does not. If endorsement is required, submission
  waits until an endorser responds, which is not within the hour.
- PDF-only submission is accepted because the PDF was produced by WeasyPrint from HTML, not
  from TeX. The package checks that every font is embedded and no JavaScript is present.
- Timing: submissions received by 14:00 Eastern on a weekday are announced at 20:00 Eastern
  the same day. The next cutoff is today, Tuesday, 14:00 Eastern. A submission made now will
  be announced tonight and mailed to subscribers tomorrow morning. It is not instant.
- Metadata to paste is in `arxiv/metadata.txt`.

**Animals: yes, mechanically, but the author must supply what the package cannot.** SuSy
(susy.mdpi.com) accepts free-format manuscripts, so the Word file is sufficient. The form
takes 30 to 60 minutes. Required at submission:

- A SuSy account for the corresponding author.
- Manuscript file (`animals/Ratnapu_Animals_manuscript.docx`), supplementary file,
  cover letter, and the figure files.
- Correspondence e-mail and affiliation entered in the form and in the manuscript (the
  manuscript currently carries the placeholder `[corresponding author e-mail]`; ORCID is
  optional).
- Suggested reviewers (MDPI asks for names, affiliations and e-mails of three or more
  potential reviewers; they are entered in the system, not in the cover letter).
- Declarations (funding, ethics, conflicts) are already in the manuscript back matter.
- Article processing charge: CHF 2400 on acceptance (the APC page, checked today). No fee at
  submission.
- MDPI permits prior preprints, and the cover letter has a sentence to add the arXiv
  identifier.

**Recommendation.** Mechanically possible for both. On the merits, post to arXiv now if a
timestamp is wanted; submit to Animals only after deciding whether to do the expert
adjudication of the boundary windows and the human-on-stills control, since both external
and panel reviews put acceptance without them at roughly even odds and the manuscript
cannot be substantively changed once under review.

## What is in each package

### `animals/`

| File | Purpose |
|---|---|
| `Ratnapu_Animals_manuscript.docx` | Manuscript on the Animals Word template: title, author, affiliation, Simple Summary (193 words), Abstract (200 words), 10 keywords, numbered MDPI sections (1 to 5, Limitations as 4.1), back matter (Supplementary Materials, Author Contributions, Funding, IRB, Informed Consent, Data Availability, Acknowledgments including the generative-AI disclosure, Conflicts of Interest), references in MDPI numeric style. |
| `Ratnapu_Animals_manuscript.pdf` | Rendering of the same content for checking. |
| `Ratnapu_Animals_supplementary.docx` / `.pdf` | Tables S1 to S8. |
| `Ratnapu_Animals_cover_letter.docx` | Cover letter with the two statements MDPI requires, the AI-use disclosure, and a placeholder for the arXiv identifier. |
| `figures/` | Figures 1 to 3 as PNG (1440 px wide, 200 dpi) and PDF. |
| `Ratnapu_Animals_latex_for_overleaf.zip` and `latex/` | The same manuscript on the MDPI LaTeX class (`Definitions/mdpi.cls`, journal option `animals`). Not compiled here: this environment has no TeX. Open on Overleaf; expect to fix pandoc longtables if the class objects. Optional; the Word file is the primary submission. |
| `manuscript.md`, `supplementary.md`, `cover_letter.md` | Sources. |

### `arxiv/`

| File | Purpose |
|---|---|
| `Ratnapu_arxiv.pdf` | The paper as built (25 pages, fonts embedded, no JavaScript). |
| `metadata.txt` | Title, author, abstract (1316 characters, limit 1920), comments, categories (q-bio.QM primary; cs.CV, cs.CL cross-lists), licence suggestion. |

## Author-only items before either submission

1. Replace `[corresponding author e-mail]` and, if wanted, `[ORCID iD, if available]` in
   `analysis/make_submission.py` (EMAIL, ORCID) and rebuild. Add a department to the
   affiliation if one applies.
2. Choose the Animals section in the cover letter (Zoo Animals, Behaviour and Welfare, or as
   the editorial office lists them at submission).
3. Prepare three or more suggested reviewers for the SuSy form.
4. Decide the arXiv licence (CC BY 4.0 is suggested; MDPI publishes under CC BY).
5. Optional: a 300 to 1500 character author biography for SciProfiles.

## Steps

**arXiv.** Log in at arxiv.org/submit. Start new submission. Choose "PDF only" as the
format. Upload `arxiv/Ratnapu_arxiv.pdf`. Paste title, authors, abstract, comments from
`metadata.txt`. Primary q-bio.QM; add cs.CV and cs.CL as cross-lists. Choose the licence.
Preview the processed PDF, confirm, submit. Note the submission identifier for the cover
letter.

**Animals.** Log in at susy.mdpi.com. Submit Manuscript, journal Animals, article type
Article. Upload the manuscript docx, the supplementary docx, figures, and the cover letter.
Enter author, affiliation, correspondence e-mail, keywords, and suggested reviewers. Confirm
the declarations. Submit. The editorial office performs a pre-check (typically within a few
days) before review.
