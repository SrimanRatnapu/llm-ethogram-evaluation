#!/usr/bin/env python3
"""Build the submission packages from the generated paper (paper/main.md).

  paper/submission/animals/   Word manuscript on the Animals template, supplementary file,
                              cover letter, figures, LaTeX version on the MDPI class (for Overleaf),
                              and a checklist.  Animals accepts free-format submission.
  paper/submission/arxiv/     PDF plus metadata for a PDF-only arXiv submission.

Numbers in the new front matter (Simple Summary, 200-word abstract) come from
data/clean_analysis.json and paper/derived.json, as in the paper generator.
"""
import json, re, shutil, subprocess, sys, zipfile
from pathlib import Path
import pypandoc

ROOT = Path(__file__).resolve().parent.parent
PAPER = ROOT / "paper"; SUB = PAPER / "submission"; AN = SUB / "animals"; AX = SUB / "arxiv"; TPL = SUB / "templates"
for d in (AN, AN / "figures", AN / "latex", AN / "latex" / "figures", AX): d.mkdir(parents=True, exist_ok=True)
R = json.load(open(ROOT / "data" / "clean_analysis.json")); D = json.load(open(PAPER / "derived.json"))
H, C, main, sp, RL, R2 = R["human"], R["corpus"], R["main"], R["baselines"]["species_prior"], R["relabel"], R["rev2"]
mm = {r["model"]: r for r in main}
def f3(x): return f"{x:.3f}"
def pct(x): return f"{100*x:.0f}%"
def cis(c): return f"[{c[0]:+.3f}, {c[1]:+.3f}]"
REPO = "https://github.com/SrimanRatnapu/llm-ethogram-evaluation"

TITLE = "Zero-Shot Multimodal Language Models as Ethogram Annotators on Zoo Webcam Footage: Where They Disagree with Human Observers, and What Their Own Descriptions Reveal"
AUTHOR = "Sriman Ratnapu"
AFFIL = "University of California, Santa Cruz, Santa Cruz, CA 95064, USA"
EMAIL = "sratnapu@ucsc.edu"
ORCID = ""
KEYWORDS = ["ethogram", "behavioural annotation", "zoo animals", "multimodal large language models", "vision-language models", "inter-observer reliability", "activity budget", "elephant", "giraffe", "giant panda"]

SIMPLE_SUMMARY = f"""Zoos record animal behaviour to monitor welfare, and doing so by hand is slow. Artificial-intelligence models that can look at pictures and read instructions might do part of this work. We tested four such models on {H['n']} short clips from public zoo webcams of elephants, giraffes and giant pandas, comparing their labels with those of two people who had watched the same clips and almost always agreed. The models agreed with the people only about half to two thirds of the time, and no model did better than simply guessing the most common behaviour for each species. Most of the disagreements fell into three situations: elephants using food-dispensing toys, giraffes standing still, and pandas eating while sitting. Each model also wrote a short sentence describing what it saw, and reading those sentences showed three different reasons for disagreement: sometimes the model did not mention the deciding detail, sometimes it saw the detail but applied the category rules wrongly, and sometimes the people's own labels were inconsistent. The sentences are a cheap way to find clips a keeper should check, but zoos should not yet rely on these models for feeding or resting behaviour."""

ABSTRACT = f"""Multimodal large language models can label animal behaviour from video frames and a written taxonomy with no training data, but agreement with human annotators says little about where disagreement arises. We evaluated GPT-5.6, Claude Opus 5, Claude Sonnet 5 and Claude Haiku 4.5 against two independent annotators (kappa {f3(H['kappa'])}) on {H['n']} ten-second windows from {C['videos']} zoo webcam recordings of elephants, giraffes and giant pandas, with three runs per model and video- and camera-clustered intervals. Accuracy on the {C['gold_n']} consensus windows was {f3(D['acc_min'])} to {f3(D['acc_max'])}; no model exceeded a per-species lookup table ({f3(sp['acc'])}) on accuracy or kappa. A third to two thirds of each model's errors fell in three species-specific cells: elephants at enrichment feeders, standing giraffes, and sitting pandas described as eating but coded Resting by the humans. Re-deriving each label from the model's own 15-word description, without frames, reproduced it for {pct(D['suff_min'])} to {pct(D['suff_max'])} of annotations and changed accuracy by at most {f3(D['armA_absdelta_max'])}; read cell by cell, the descriptions point to candidate explanations in the input, the taxonomy's application, and the human labels. Per-video label proportions of the best model were {f3(R2['budget']['GPT-5.6']['mean_tvd'])} (total variation) from one annotator's, against {f3(R2['budget']['human2']['mean_tvd'])} between annotators. The descriptions cheaply flag windows for human review."""
assert len(SIMPLE_SUMMARY.split()) <= 200, len(SIMPLE_SUMMARY.split()); assert len(ABSTRACT.split()) <= 200, len(ABSTRACT.split())

# ------------------------------------------------------------------ body from paper/main.md
src = (PAPER / "main.md").read_text(); body = src.split("\n---\n", 1)[1] if src.startswith("---") else src
body = body.split("\n# Data and code availability")[0] if "# Data and code availability" in body else body.split("\n# References")[0]
# supplementary results: keep prose, extract Table S blocks
sec_re = re.compile(r"\n## Supplementary results\n(.*?)(?=\n# Discussion)", re.S)
supp_text = sec_re.search(body).group(1)
blocks = re.findall(r"(^Table S\d+\..*?)(?=^Table S\d+\.|\Z)", supp_text, re.S | re.M)
supp_prose = supp_text.split("\nTable S1.")[0].strip()
body = sec_re.sub("\n## Additional analyses\n" + supp_prose + "\n\nTables S1 to S8 in the Supplementary Materials give the clustering diagnostics, rationale sufficiency by label, the full rater kappa matrix, source-video provenance and camera clusters, agreement with each annotator on all windows, exclusion sensitivities, the note-coding rules, and the keeper-routing measurement.\n", body)
# section numbering (MDPI)
top = {"Introduction": "1. Introduction", "Materials and methods": "2. Materials and Methods", "Results": "3. Results", "Discussion": "4. Discussion", "Conclusion": "5. Conclusions"}
out, n1, n2 = [], 0, 0
for line in body.split("\n"):
    if line.startswith("# "):
        name = line[2:].strip()
        if name == "Limitations": n2 += 1; out.append(f"## {n1}.{n2}. Limitations"); continue
        n1 = {"Introduction": 1, "Materials and methods": 2, "Results": 3, "Discussion": 4, "Conclusion": 5}[name]; n2 = 0
        out.append(f"# {top[name]}")
    elif line.startswith("## "):
        n2 += 1; t = line[3:].strip(); out.append(f"## {n1}.{n2}. {t[0].upper() + t[1:]}")
    else: out.append(line)
body = "\n".join(out)

front = f"""---
title: "{TITLE}"
bibliography: refs.bib
---

**{AUTHOR}** ^1,\\*^{(" " + ORCID) if ORCID else ""}

^1^ {AFFIL}

\\* Correspondence: {EMAIL}

**Simple Summary:** {SIMPLE_SUMMARY}

**Abstract:** {ABSTRACT}

**Keywords:** {"; ".join(KEYWORDS)}

"""
back = f"""

**Supplementary Materials:** The following supporting information can be downloaded at the journal's website: Tables S1 to S8 (clustering diagnostics; rationale sufficiency by label; rater kappa matrix; source-video provenance and camera clusters; agreement with each annotator on all {H['n']} windows; exclusion sensitivities; note-coding rules; keeper-routing measurement).

**Author Contributions:** Conceptualization, methodology, software, validation, formal analysis, investigation, data curation, writing, visualization and project administration: S.R. The author has read and agreed to the published version of the manuscript.

**Funding:** This research received no external funding.

**Institutional Review Board Statement:** Not applicable. The study analysed footage of zoo animals that the holding institutions had published for public viewing; no animal was handled, approached or disturbed, and no human participants were involved.

**Informed Consent Statement:** Not applicable.

**Data Availability Statement:** The video manifest and per-video provenance, both annotators' labels, all {D['notes_total']} model annotations with confidence scores and free-text notes, all re-labelled outputs, the prompts, the inference and re-labelling scripts, and the single script that regenerates every number in this article are available at {REPO}. Raw video is not redistributed; three of the {C['videos']} source videos were no longer online at the time of writing.

**Acknowledgments:** The author thanks the second annotator for independent labelling of the full corpus. Generative AI tools (Claude, Anthropic) were used to write analysis code, to generate the manuscript text from the analysis output, and to run simulated peer review; the author reviewed and takes responsibility for all content. The annotated models (GPT-5.6; Claude Opus 5, Sonnet 5 and Haiku 4.5) were the objects of study, as described in Section 2.

**Conflicts of Interest:** The author declares no conflicts of interest.

# References

::: {{#refs}}
:::
"""
(AN / "manuscript.md").write_text(front + body + back)
shutil.copy(PAPER / "refs.bib", AN / "refs.bib")
csl = TPL / "mdpi.csl"
common = ["--citeproc", f"--bibliography={AN/'refs.bib'}", "--resource-path", f"{PAPER}:{AN}"] + ([f"--csl={csl}"] if csl.exists() else [])
pypandoc.convert_file(str(AN / "manuscript.md"), "docx", outputfile=str(AN / "Ratnapu_Animals_manuscript.docx"), extra_args=common + [f"--reference-doc={TPL/'animals-template.docx'}"])
pypandoc.convert_file(str(AN / "manuscript.md"), "html", outputfile=str(AN / "manuscript.html"), extra_args=common + ["--standalone", f"--css={PAPER/'style.css'}", "--embed-resources"])
subprocess.run([sys.executable, "-m", "weasyprint", str(AN / "manuscript.html"), str(AN / "Ratnapu_Animals_manuscript.pdf")], check=True)

# ------------------------------------------------------------------ supplementary file
supp_md = f"""---
title: "Supplementary Materials for: {TITLE}"
---

**{AUTHOR}** ^1,\\*^

^1^ {AFFIL}; \\* Correspondence: {EMAIL}

These tables are referred to from the main text. Every value is regenerated from the released files by the analysis script at {REPO}.

""" + "\n\n".join(b.strip() for b in blocks) + "\n"
(AN / "supplementary.md").write_text(supp_md)
pypandoc.convert_file(str(AN / "supplementary.md"), "docx", outputfile=str(AN / "Ratnapu_Animals_supplementary.docx"), extra_args=[f"--reference-doc={TPL/'animals-template.docx'}"])
pypandoc.convert_file(str(AN / "supplementary.md"), "html", outputfile=str(AN / "supplementary.html"), extra_args=["--standalone", f"--css={PAPER/'style.css'}", "--embed-resources"])
subprocess.run([sys.executable, "-m", "weasyprint", str(AN / "supplementary.html"), str(AN / "Ratnapu_Animals_supplementary.pdf")], check=True)

# ------------------------------------------------------------------ figures
for f in sorted((PAPER / "figures").glob("fig*")): shutil.copy(f, AN / "figures" / f.name); shutil.copy(f, AN / "latex" / "figures" / f.name)

# ------------------------------------------------------------------ cover letter
cover = f"""---
title: "Cover letter"
---

{AUTHOR}
{AFFIL}
{EMAIL}

[Date]

Editor-in-Chief, *Animals*

Dear Editor,

I am submitting the manuscript "{TITLE}" for consideration as a Research Article in *Animals* [Section: Zoo Animals, Behaviour and Welfare; or as the editorial office advises].

Zoos increasingly have continuous webcam footage and increasingly few hours in which to code it. Multimodal large language models can return an ethogram label from a handful of frames and a written taxonomy with no training data, and several recent studies have reported their agreement with human coders. What those studies do not establish is where the disagreement comes from. This manuscript evaluates four such models against two independent human annotators on {H['n']} ten-second windows of public zoo webcam footage of elephants, giraffes and giant pandas, with three replicate runs per model and inference that respects the clustering of windows within videos and cameras. It then uses a device that requires no new video: each model annotation carries a 15-word description of what the model saw, and re-deriving the label from that description alone, with and without husbandry knowledge, locates the disagreement. Three species-specific boundaries hold a third to two thirds of each model's errors; no model beats a per-species lookup table on accuracy; and the descriptions separate three candidate explanations for the disagreement, in the input, in the taxonomy's application, and in the human labels themselves. The practical message for a behaviour team is concrete: the descriptions are a cheap way to route windows to a keeper, and feeding and resting categories for these species should not yet be left to a zero-shot model.

The study is an exploratory case study on a small corpus, and the manuscript says so. Its strengths are the independent two-annotator reference, replication, clustered inference, a covariate baseline, and a fully released, regenerable analysis; its limitations, including non-expert annotators and still-frame input, are stated in the text. I believe it fits the journal's interest in methods for behavioural monitoring and welfare assessment of zoo-housed animals.

We confirm that neither the manuscript nor any parts of its content are currently under consideration for publication with or published in another journal. All authors have approved the manuscript and agree with its submission to *Animals*. [If a preprint is posted on arXiv before submission, add: A preprint of this manuscript has been posted on arXiv (identifier to be added).]

Generative AI tools (Claude, Anthropic) were used to write analysis code and to draft the manuscript text from the analysis output; this is disclosed in the Acknowledgments, and the author takes full responsibility for the content.

Suggested reviewers will be entered in the submission system.

Sincerely,

{AUTHOR}
"""
(AN / "cover_letter.md").write_text(cover)
pypandoc.convert_file(str(AN / "cover_letter.md"), "docx", outputfile=str(AN / "Ratnapu_Animals_cover_letter.docx"))

# ------------------------------------------------------------------ LaTeX on the MDPI class (untested here: no TeX in this environment)
latex_body = pypandoc.convert_file(str(AN / "manuscript.md"), "latex", extra_args=["--natbib", "--resource-path", f"{PAPER}:{AN}"])
latex_body = latex_body.replace("\\citep{", "\\cite{").replace("\\citet{", "\\cite{")
# drop the pandoc front-matter paragraphs (author line .. keywords) and the References heading; the class renders those
latex_body = re.sub(r"\A.*?(?=\\section\{1\. Introduction\})", "", latex_body, flags=re.S)
latex_body = re.sub(r"\\section\{References\}.*\Z", "", latex_body, flags=re.S)
latex_body = re.sub(r"\\section\{\d+\. ", "\\\\section{", latex_body); latex_body = re.sub(r"\\subsection\{\d+\.\d+\. ", "\\\\subsection{", latex_body)
latex_body = re.sub(r"\\includegraphics(\[[^\]]*\])?\{figures/", "\\\\includegraphics[width=\\\\linewidth]{figures/", latex_body)
def tex(s): return s.replace("&", "\\&").replace("%", "\\%").replace("_", "\\_")
tex_doc = f"""%% Built by analysis/make_submission.py from paper/main.md. Compile with the MDPI class (Definitions/) on Overleaf or a full TeX Live;
%% this environment has no TeX, so this file is untested. Tables are pandoc longtables; the editorial office reformats tables on acceptance.
\\documentclass[animals,article,submit,oneauthor]{{Definitions/mdpi}}
\\usepackage{{longtable,booktabs,array,calc,float}}
\\providecommand{{\\tightlist}}{{\\setlength{{\\itemsep}}{{0pt}}\\setlength{{\\parskip}}{{0pt}}}}
\\providecommand{{\\pandocbounded}}[1]{{#1}}
\\firstpage{{1}}
\\makeatletter\\setcounter{{page}}{{\\@firstpage}}\\makeatother
\\pubvolume{{1}}\\issuenum{{1}}\\articlenumber{{0}}\\pubyear{{2026}}\\copyrightyear{{2026}}
\\datereceived{{ }}\\daterevised{{ }}\\dateaccepted{{ }}\\datepublished{{ }}
\\Title{{{tex(TITLE)}}}
\\TitleCitation{{{tex(TITLE)}}}
\\Author{{{AUTHOR} $^{{1,}}$*}}
\\AuthorNames{{{AUTHOR}}}
\\AuthorCitation{{Ratnapu, S.}}
\\address[1]{{%
$^{{1}}$ \\quad {tex(AFFIL)}}}
\\corres{{Correspondence: {tex(EMAIL)}}}
\\simplesumm{{{tex(SIMPLE_SUMMARY)}}}
\\abstract{{{tex(ABSTRACT)}}}
\\keyword{{{"; ".join(KEYWORDS)}}}
\\begin{{document}}
{latex_body}
\\supplementary{{The following supporting information can be downloaded at the journal's website: Tables S1 to S8.}}
\\authorcontributions{{Conceptualization, methodology, software, validation, formal analysis, investigation, data curation, writing, visualization and project administration: S.R. The author has read and agreed to the published version of the manuscript.}}
\\funding{{This research received no external funding.}}
\\institutionalreview{{Not applicable. The study analysed footage of zoo animals that the holding institutions had published for public viewing; no animal was handled, approached or disturbed, and no human participants were involved.}}
\\informedconsent{{Not applicable.}}
\\dataavailability{{All labels, model annotations, prompts, scripts and the per-video provenance table are available at \\url{{{REPO}}}. Raw video is not redistributed.}}
\\acknowledgments{{The author thanks the second annotator for independent labelling of the full corpus. Generative AI tools (Claude, Anthropic) were used to write analysis code, to generate the manuscript text from the analysis output, and to run simulated peer review; the author reviewed and takes responsibility for all content.}}
\\conflictsofinterest{{The author declares no conflicts of interest.}}
\\begin{{adjustwidth}}{{-\\extralength}}{{0cm}}
\\reftitle{{References}}
\\bibliography{{refs}}
\\PublishersNote{{}}
\\end{{adjustwidth}}
\\end{{document}}
"""
(AN / "latex" / "main.tex").write_text(tex_doc)
shutil.copy(PAPER / "refs.bib", AN / "latex" / "refs.bib")
if (AN / "latex" / "Definitions").exists(): shutil.rmtree(AN / "latex" / "Definitions")
shutil.copytree(TPL / "Definitions", AN / "latex" / "Definitions")
with zipfile.ZipFile(AN / "Ratnapu_Animals_latex_for_overleaf.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for f in (AN / "latex").rglob("*"):
        if f.is_file(): z.write(f, f.relative_to(AN / "latex"))

# ------------------------------------------------------------------ arXiv package
shutil.copy(PAPER / "main.pdf", AX / "Ratnapu_arxiv.pdf")
import pypdf
rd = pypdf.PdfReader(str(AX / "Ratnapu_arxiv.pdf")); fonts = set(); unembedded = set(); js = False
for pg in rd.pages:
    res = pg.get("/Resources") or {}
    for k, v in (res.get("/Font") or {}).items():
        fo = v.get_object(); name = str(fo.get("/BaseFont")); fonts.add(name)
        desc = fo.get("/FontDescriptor"); dd = desc.get_object() if desc else None
        if dd is not None and not any(x in dd for x in ("/FontFile", "/FontFile2", "/FontFile3")): unembedded.add(name)
    if "/AA" in pg or "/JS" in str(pg.get("/Annots", "")): js = True
plain_abs = ABSTRACT.replace("\n", " ")
meta = f"""arXiv submission metadata (fill the web form with these; PDF-only submission, the PDF was produced by WeasyPrint from HTML, not from TeX, so arXiv accepts it without source)

Title:
{TITLE}

Authors:
{AUTHOR} (University of California, Santa Cruz)

Abstract ({len(plain_abs)} characters; arXiv limit 1920):
{plain_abs}

Comments:
{len(rd.pages)} pages, 3 figures, 18 tables plus 8 supplementary tables. Code and data: {REPO}

Primary category:  q-bio.QM (Quantitative Methods)
Cross-lists:       cs.CV (Computer Vision and Pattern Recognition); cs.CL (Computation and Language)
License:           CC BY 4.0 recommended (compatible with later open-access publication in Animals)
Journal-ref / DOI: leave blank

PDF checks on {AX/'Ratnapu_arxiv.pdf'}: pages={len(rd.pages)}; fonts={len(fonts)}; unembedded fonts={sorted(unembedded) or 'none'}; javascript={js}; producer={rd.metadata.get('/Producer') if rd.metadata else None}
"""
(AX / "metadata.txt").write_text(meta)
print("wrote", sorted(p.name for p in AN.iterdir()), "|", sorted(p.name for p in AX.iterdir()))
print("simple summary words", len(SIMPLE_SUMMARY.split()), "| abstract words", len(ABSTRACT.split()), "| arXiv abstract chars", len(plain_abs))
print("PDF fonts unembedded:", sorted(unembedded) or "none", "| js:", js, "| pages:", len(rd.pages))
print("supplementary blocks:", len(blocks))
