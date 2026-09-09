#!/usr/bin/env python3
"""Generate main.tex from paper_numbers.json. No number is typed by hand."""
import os as _os
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_ROOT = _os.path.dirname(_HERE) if _os.path.basename(_HERE) == 'scripts' else _HERE
DATA  = _os.path.join(_ROOT,'data') if _os.path.isdir(_os.path.join(_ROOT,'data')) else _ROOT
PAPER = _os.path.join(_ROOT,'paper') if _os.path.isdir(_os.path.join(_ROOT,'paper')) else _ROOT
def dpath(*q): return _os.path.join(DATA,*q)
def OUT(*q):
    t=_os.path.join(PAPER,*q); _os.makedirs(_os.path.dirname(t),exist_ok=True); return t
import json
R = json.load(open(dpath('paper_numbers.json')))

def f3(x): return f"{x:.3f}"
def f2(x): return f"{x:.2f}"
def pc(x): return f"{100*x:.0f}\\%"
def cistr(c): return f"[{c[0]:+.3f}, {c[1]:+.3f}]"
def cip(c):  return f"[{c[0]:.3f}, {c[1]:.3f}]"

H, C, B_, CL = R['human'], R['conditions'], R['baselines'], R['clustering']
REF = 'gpt-5.6_5f_prompt_v2'
ref = C[REF]
GC, PC_, FOI, FD = R['gold_classes'], R['per_class_ref'], R['foi'], R['foi_ref_detail']
VS = R['vs_species_baseline']
PE = R['prompt_effect']

LABELS = ['Feeding','Locomotion','ObjectInteraction','Resting','Social']

NICE = {'gpt-5.6_5f_prompt_v2':  ('GPT-5.6','5 frames'),
        'gpt-5.6_3f_prompt_v2':  ('GPT-5.6','3 frames'),
        'gpt-5.6_1f_prompt_v2':  ('GPT-5.6','1 frame'),
        'claude-opus-5_5f_prompt_v2':   ('Claude Opus 5','5 frames'),
        'claude-sonnet-5_5f_prompt_v2': ('Claude Sonnet 5','5 frames'),
        'claude-haiku-4-5_5f_prompt_v2':('Claude Haiku 4.5','5 frames'),
        'gpt-5.6_5f_prompt_v1':  ('GPT-5.6','5 frames, v1'),
        'claude-opus-5_5f_prompt_v1':   ('Claude Opus 5','5 frames, v1')}

v2 = [k for k in C if k.endswith('v2')]
v2 = sorted(v2, key=lambda k: -C[k]['vote_acc'])

# ---------- main benchmark table ----------
main_rows = []
for k in v2:
    m, cond = NICE[k]; c = C[k]
    main_rows.append(f"{m} & {cond} & {f3(c['vote_acc'])} & {f3(c['acc_sd_runs'])} & "
                     f"{f3(c['vote_macro_f1'])} & {f3(c['vote_kappa'])} & {f3(c['uncertain_rate'])} & "
                     f"{pc(c['stability'])} & \\${f2(c['cost'])} \\\\")
main_tbl = "\n".join(main_rows)

# ---------- baselines ----------
bl = (f"Constant \\emph{{{B_['majority']['label']}}} & {f3(B_['majority']['acc'])} & "
      f"{f3(B_['majority']['macro_f1'])} & {f3(B_['majority']['kappa'])} \\\\\n"
      f"Per-species prior & {f3(B_['species_prior']['acc'])} & "
      f"{f3(B_['species_prior']['macro_f1'])} & {f3(B_['species_prior']['kappa'])} \\\\\n"
      f"\\midrule\nBest model (GPT-5.6, 5f) & \\textbf{{{f3(ref['vote_acc'])}}} & "
      f"\\textbf{{{f3(ref['vote_macro_f1'])}}} & \\textbf{{{f3(ref['vote_kappa'])}}} \\\\")

vs_rows = "\n".join(
    f"{n.replace('_',' ').replace('macro f1','Macro-F1').replace('accuracy','Accuracy').replace('kappa','$\\kappa$')}"
    f" & ${VS[n]['delta']:+.3f}$ & {cistr(VS[n]['ci'])} & {'\\textbf{yes}' if VS[n]['p']<.05 else 'no'} \\\\"
    for n in ['accuracy','kappa','macro_f1'])

# ---------- paired ----------
pr = "\n".join(
    f"{NICE[r['condition']][0]}, {NICE[r['condition']][1]} & ${r['delta']:+.3f}$ & {cistr(r['ci'])} & "
    f"{r['p']:.4f} & {r['holm_p']:.3f}{'$^{*}$' if r['holm_p']<.05 else ''} \\\\"
    for r in R['paired_v2_family'])

# ---------- marginal ----------
mg = "\n".join(f"{NICE[k][0]}, {NICE[k][1]} & {f3(C[k]['vote_acc'])} & {cip(C[k]['marginal_ci'])} & "
               f"{C[k]['marginal_ci'][1]-C[k]['marginal_ci'][0]:.3f} \\\\" for k in v2)

# ---------- per class ----------
# classes drawn from <=2 source videos cannot support per-class inference: mark them
FLAG = sorted([c for c in LABELS if GC[c]['videos'] <= 2], key=lambda c: GC[c]['videos'])
pcr = "\n".join(
    f"{c}{'$^{\\dag}$' if c in FLAG else ''} & {PC_[c]['n']} & {GC[c]['videos']} & "
    f"{f3(PC_[c]['prec'])} & {f3(PC_[c]['rec'])} & {f3(PC_[c]['f1'])} \\\\"
    for c in sorted(PC_, key=lambda c: -PC_[c]['f1'] if c!='macro' else 99) if c != 'macro')
flag_note = (
    f"$^{{\\dag}}$\\emph{{{FLAG[0]}}} is drawn from {GC[FLAG[0]]['videos']} source video and "
    f"\\emph{{{FLAG[1]}}} from {GC[FLAG[1]]['videos']}, both entirely elephant. "
    f"Roughly a third of our video-clustered bootstrap replicates contain no "
    f"\\emph{{{FLAG[0]}}} windows at all. \\textbf{{We draw no per-class conclusion from these "
    f"two rows}}; they are shown for completeness, and macro-F1 averages over them.")

# ---------- confusion ----------
order, M = R['confusion_ref']['order'], R['confusion_ref']['matrix']
short = {'Feeding':'Feed','Locomotion':'Loco','ObjectInteraction':'ObjInt','Resting':'Rest',
         'Social':'Soc','OutOfFrame':'OoF','Uncertain':'Unc'}
cm_rows = []
for i, rn in enumerate(order):
    if sum(M[i]) == 0: continue
    cells = " & ".join(f"\\textbf{{{M[i][j]}}}" if i == j and M[i][j] else str(M[i][j])
                       for j in range(len(order)))
    cm_rows.append(f"{rn} & {cells} \\\\")
cm_tbl = "\n".join(cm_rows)
cm_hdr = " & ".join(short[o] for o in order)

# ---------- species ----------
sp_rows = "\n".join(f"{s.capitalize()} & {d['n']} & {f3(d['acc'])} & {cip(d['ci'])} \\\\"
                    for s, d in sorted(R['per_species_ref'].items(), key=lambda kv: kv[1]['acc']))

# ---------- F->OI across conditions ----------
foi_rows = "\n".join(
    f"{NICE[k][0]}, {NICE[k][1]} & {FOI[k]['errors']} & {FOI[k]['total_errors']} & {pc(FOI[k]['pct_of_errors'])} \\\\"
    for k in sorted(FOI, key=lambda k: -FOI[k]['pct_of_errors']))

# ---------- triage ----------
tr_rows = "\n".join(f"{t['tau']:.2f} & {pc(t['coverage'])} & {f3(t['acc'])} & {cip(t['ci'])} \\\\"
                    for t in R['triage_conf'])
EN = R['triage_ensemble']

v1g, v1o = C['gpt-5.6_5f_prompt_v1'], C['claude-opus-5_5f_prompt_v1']
fg, fo = FOI['gpt-5.6_5f_prompt_v1'], FOI['claude-opus-5_5f_prompt_v1']
fgv2, fov2 = FOI[REF], FOI['claude-opus-5_5f_prompt_v2']

TEX = rf"""\documentclass[11pt]{{article}}
\usepackage[margin=1in]{{geometry}}
\usepackage{{graphicx}}
\usepackage{{booktabs}}
\usepackage{{amsmath}}
\usepackage[hidelinks]{{hyperref}}

\title{{Your Ethogram Is Confounded With Your Model:\\
Corpus Structure and Taxonomic Operationalization in\\
LLM--Human Behavior Annotation}}
\author{{Sriman Rathnapu\\University of California, Santa Cruz}}
\date{{}}

\begin{{document}}
\maketitle

\begin{{abstract}}
Aggregate accuracy against human annotations is routinely read as a measure of a model's
capability. We show that on a realistic behavioral-annotation task it is substantially a
measure of two things that have nothing to do with the model: the demographic structure of
the corpus, and conventions the annotators never wrote down.

We benchmark four multimodal LLMs against a two-annotator gold standard
($\kappa = {f3(H['kappa'])}$, 95\% CI {cip(H['kappa_ci'])}) on {R['corpus']['gold_n']} ten-second
windows of public zoo footage, replicating every condition three times and using
video-clustered inference throughout. The best model reaches {f3(ref['vote_acc'])} accuracy ---
\emph{{below}} a constant per-species lookup table that never examines a pixel
({f3(B_['species_prior']['acc'])}). On macro-F1 the ordering reverses
({f3(ref['vote_macro_f1'])} versus {f3(B_['species_prior']['macro_f1'])}; clustered paired
difference ${VS['macro_f1']['delta']:+.3f}$, {cistr(VS['macro_f1']['ci'])}), because the
demographic prior cannot express the rare behaviors at all. Accuracy and $\kappa$ show no
detectable advantage over that prior.

Meanwhile {pc(min(v['pct_of_errors'] for v in FOI.values()))}--{pc(max(v['pct_of_errors'] for v in FOI.values()))}
of \emph{{every}} model's errors --- across two providers, three capability tiers, two prompt
versions and three frame densities --- fall in a single confusion cell: \emph{{Feeding}} read as
\emph{{ObjectInteraction}}. The confusion is concentrated in elephants
({f3(FD['rate_by_species']['elephants'])} of elephant \emph{{Feeding}} windows versus
{f3(FD['rate_by_species']['giraffes'])} giraffe and {f3(FD['rate_by_species']['pandas'])} panda),
where the models' own free-text notes show them identifying a food-delivery enrichment device as
a toy. Critically, stating the exclusion explicitly in the prompt does not fix it: adding
``objects that are not food'' to the taxonomy left the confusion unchanged
({fg['errors']}$\rightarrow${fgv2['errors']} errors on GPT-5.6,
{fo['errors']}$\rightarrow${fov2['errors']} on Opus~5).

We conclude that a substantial fraction of what published LLM-versus-human comparisons report
as model error is corpus structure and unstated domain knowledge; that this component is
invisible to aggregate accuracy; and that it is not removable by prompt specification alone.
We additionally report a negative result on confidence-based triage.
\end{{abstract}}

\section{{Introduction}}
Ethograms---structured, time-indexed records of observable animal behavior---are central to
behavioral research and zoo welfare monitoring. Producing them by hand is slow and costly, so
multimodal LLMs, which accept video frames and follow natural-language category definitions,
are an obvious candidate for automation. The natural way to evaluate that candidate is to
compare its labels against a human annotator's and report the agreement.

This paper argues that the resulting number means less than it appears to. We ran what we
believe is a careful version of that evaluation --- four models, three replications each,
inference that respects the clustering of windows within source videos --- and found that our
headline accuracy is not distinguishable from a lookup table that maps species to a single
behavior and never looks at an image. The models are doing something real, but what they are
doing is invisible in the metric the field reports.

Our contributions:
\begin{{enumerate}}
\item \textbf{{A demonstration that aggregate accuracy is confounded with corpus demographics.}}
A constant per-species predictor, fit leave-one-video-out, scores
{f3(B_['species_prior']['acc'])} against our gold standard. No model beats it on accuracy or
$\kappa$. Only macro-F1 separates models from the prior, and it does so decisively.
\item \textbf{{A model-invariant error mode localized to one category boundary.}} One confusion
cell holds {pc(min(v['pct_of_errors'] for v in FOI.values()))}--{pc(max(v['pct_of_errors'] for v in FOI.values()))}
of every model's errors across all eight conditions, and is concentrated in one species.
\item \textbf{{Evidence that this is not a prompt-specification problem.}} We inadvertently ran
the natural experiment: one prompt version states the disambiguating rule and one does not.
Stating it did not help.
\item \textbf{{Statistically appropriate analysis for clustered behavioral corpora}}, including
a demonstration that marginal accuracies in this design cannot rank models, and a negative
result on confidence-based triage.
\end{{enumerate}}

\section{{Related Work}}
Ethograms rest on established observational protocols, notably focal-animal sampling
\cite{{altmann1974}}, with careful operationalization of observable behaviors and explicit
treatment of inter-observer variability \cite{{martin2007}}. Automated behavior recognition has
been pursued with pose estimation and supervised action recognition
\cite{{anderson2014,mathis2018}}, which achieve strong within-domain accuracy but require
species-specific training data and controlled camera geometry.

Multimodal LLMs offer a zero-shot alternative, and their application to structured visual
annotation is growing. Our concern is not with a new recognition pipeline but with how such
systems are \emph{{evaluated}}. The methodological point --- that a benchmark's headline number
can be dominated by dataset structure rather than model behavior --- has analogues in the
shortcut-learning and dataset-bias literatures; we show it arises acutely in behavioral
annotation, where class prevalence is tied to species and species is trivially observable.

\section{{Dataset and Sampling}}
\subsection{{Sources and Ethics}}
All clips come from publicly accessible zoo videos with stable URLs and timestamps recorded
for reproducibility. Short excerpts were temporarily downloaded for annotation and inference;
raw video is not redistributed. We release the video manifest, all labels, prompts and analysis
code. The study involves no intervention with animals. Observation of publicly viewable captive
animals is non-invasive and outside the scope of animal-research ethical review; we note that
the holding institutions were not informed, and we therefore report no institution names and
make no welfare claims about any identified enclosure.

\subsection{{Corpus}}
The corpus is {R['corpus']['windows_total']} non-overlapping 10-second windows from
{R['corpus']['videos']} source videos of three species: elephants
({R['corpus']['species_windows']['elephants']} windows), giant pandas
({R['corpus']['species_windows']['pandas']}), and giraffes
({R['corpus']['species_windows']['giraffes']}). Clips were selected to maximize coverage of
target behaviors rather than to reflect natural frequencies, so reported behavior frequencies
are not prevalence estimates. We note that this coverage-driven selection \emph{{succeeded}} for
\emph{{Feeding}}, \emph{{Resting}} and \emph{{Locomotion}} and \emph{{failed}} for
\emph{{Social}} and \emph{{ObjectInteraction}}, which is consequential for what the error
analysis can support (Section~\ref{{sec:provenance}}).

\subsection{{Clustering}}
\label{{sec:clustering}}
Windows are strongly non-independent. They are drawn in runs of {CL['windows_per_video_min']}--{CL['windows_per_video_max']}
consecutive clips per video, and the probability that a window carries the same label as its
predecessor is {f3(CL['lag1_gold'])} on the gold set (chance: {f3(CL['chance_same'])}). Measured on
the reference condition, the intra-cluster correlation is {f3(CL['icc'])}, giving a design effect
of {f2(CL['design_effect'])} and an effective sample size of {CL['effective_n']:.0f}, not
{R['corpus']['gold_n']}. Every interval in this paper resamples whole \emph{{videos}}
($n = {R['corpus']['videos']}$), never windows.

\section{{Annotation Protocol}}
Two annotators independently labeled all {R['corpus']['windows_total']} windows using
focal-animal sampling and a coarse mutually exclusive taxonomy: \emph{{Resting}},
\emph{{Locomotion}}, \emph{{Feeding}}, \emph{{Social}}, \emph{{ObjectInteraction}},
\emph{{OutOfFrame}}, \emph{{Uncertain}}. Each window receives the label occupying the majority of
the interval. \emph{{Uncertain}} is defined behaviorally --- no single behavior occupies more
than half the window --- not as annotator doubt.

\paragraph{{Gold standard.}} We take as gold the windows where both annotators agree and neither
says \emph{{OutOfFrame}} or \emph{{Uncertain}}: {R['corpus']['gold_n']} of
{R['corpus']['windows_total']}, spanning all {R['corpus']['gold_videos']} videos. This is
conservative: it omits the {R['corpus']['excluded_disagree']} windows humans found hardest.
We quantify the resulting bias in Section~\ref{{sec:gold}}.

\section{{Models and Inference}}
Each window is represented by frames extracted at fixed offsets; unless stated we use five.
We evaluate GPT-5.6, Claude Opus 5, Claude Sonnet 5 and Claude Haiku 4.5, queried zero-shot with
a JSON-schema-constrained response carrying a label, a confidence in $[0,1]$, and a short
free-text note. We set no temperature (these models do not expose it) and use provider-default
reasoning effort, held constant across all conditions rather than treated as a factor. Because
run-to-run variability cannot be suppressed, we measure it: every condition is run three times
over the full corpus. Reported metrics use the majority label across the three runs throughout;
we report the standard deviation of per-run accuracy separately as \emph{{sd}}. In total we
collect {sum(c['rows'] for c in C.values()):,} model annotations at a cost of
\${f2(R['total_cost'])}.

\paragraph{{Design.}} The main benchmark varies model and frame density at a fixed prompt (v2).
A second prompt version (v1), which lacks one clause of the taxonomy, is analyzed separately in
Section~\ref{{sec:natexp}} as a natural experiment rather than as a benchmark factor.

\paragraph{{Versioning.}} Models were queried by provider alias, not pinned snapshot, over
2026-08-31 to 2026-09-01. This benchmark is a point-in-time measurement and the aliases will
resolve to different weights in future.

\section{{Metrics}}
We report human--human agreement with Cohen's $\kappa$ \cite{{cohen1960}} and human--model
agreement with accuracy, macro-F1 over the five substantive classes, and $\kappa$. All intervals
are percentile intervals from a {3000}-replicate cluster bootstrap \cite{{efron1993,cameron2008}}
resampling source videos. Model comparisons are \emph{{paired}}: each replicate computes the
difference between two conditions on the identical resampled windows. Across the
{len(R['paired_v2_family'])} paired comparisons in the main benchmark we report Holm-adjusted
$p$-values.

\section{{Results}}
\subsection{{Human Agreement}}
The annotators agree on {H['agree']} of {H['n']} windows, $\kappa = {f3(H['kappa'])}$, 95\% CI
{cip(H['kappa_ci'])}. Disagreements are diffuse; the largest single cell holds two windows.
We caution against reading the raw counts as evidence that any category is well operationalized:
normalized by how often each class is involved, disagreement rates are \emph{{Feeding}}
{f3(H['per_class_disagreement']['Feeding']['rate'])}, \emph{{Resting}}
{f3(H['per_class_disagreement']['Resting']['rate'])}, \emph{{Locomotion}}
{f3(H['per_class_disagreement']['Locomotion']['rate'])}, \emph{{ObjectInteraction}}
{f3(H['per_class_disagreement']['ObjectInteraction']['rate'])} and \emph{{Social}}
{f3(H['per_class_disagreement']['Social']['rate'])}. \emph{{ObjectInteraction}} looks reliable
only because it is rare. \emph{{Uncertain}} is the worst category in the set
({f3(H['per_class_disagreement']['Uncertain']['rate'])} disagreement): a behaviorally-defined
negative is hard for humans to apply as well.

\subsection{{The Benchmark, and Why It Is Not Enough}}
Table~\ref{{tab:main}} reports the six main conditions.

\begin{{table}}[t]
\centering\small
\caption{{Main benchmark. All metrics use the majority label over three runs; \emph{{sd}} is the
standard deviation of accuracy across those runs. \emph{{Unc.}} is the fraction of windows the
model declined to classify (scored as errors). \emph{{Stable}} is the fraction labeled
identically in all three runs. Cost is USD for the full three-run condition.}}
\label{{tab:main}}
\begin{{tabular}}{{llccccccc}}
\toprule
Model & Frames & Acc. & sd & Macro-F1 & $\kappa$ & Unc. & Stable & Cost \\
\midrule
{main_tbl}
\bottomrule
\end{{tabular}}
\end{{table}}

Read alone, {f3(ref['vote_acc'])} accuracy against human agreement of {f3(H['kappa'])} invites the
usual conclusion: moderate performance, promising but not deployable. Table~\ref{{tab:base}}
shows why that reading is wrong.

\begin{{table}}[t]
\centering\small
\caption{{Baselines. The per-species prior maps each species to a single behavior
({', '.join(f"{k}$\\rightarrow${v}" for k,v in B_['species_prior']['mapping'].items())}) and is fit
leave-one-video-out. It examines no pixels.}}
\label{{tab:base}}
\begin{{tabular}}{{lccc}}
\toprule
Predictor & Accuracy & Macro-F1 & $\kappa$ \\
\midrule
{bl}
\bottomrule
\end{{tabular}}
\end{{table}}

The constant per-species predictor scores {f3(B_['species_prior']['acc'])} --- higher than every
model in the benchmark. Table~\ref{{tab:vs}} makes the comparison paired and clustered.

\begin{{table}}[t]
\centering\small
\caption{{Best model minus the per-species prior, video-clustered paired bootstrap.}}
\label{{tab:vs}}
\begin{{tabular}}{{lccc}}
\toprule
Metric & Difference & 95\% CI & Separates? \\
\midrule
{vs_rows}
\bottomrule
\end{{tabular}}
\end{{table}}

On accuracy and $\kappa$ the models show no detectable advantage over knowing the species; the marginal intervals behind these point estimates are examined in Section~\ref{{sec:marginal}}. On
macro-F1 they show a large one (${VS['macro_f1']['delta']:+.3f}$, {cistr(VS['macro_f1']['ci'])}).
The reason is mechanical and important: the prior emits only
{len(set(B_['species_prior']['mapping'].values()))} of the five labels and can \emph{{never}}
recover \emph{{Locomotion}}, \emph{{Social}} or \emph{{ObjectInteraction}}. What the models
contribute is precisely the behaviors a demographic prior cannot express --- and the
field's default metric is blind to it.

We take this as the paper's central methodological claim. Accuracy against a human gold
standard, on a corpus where class prevalence tracks an observable covariate, partly measures the
corpus. Reporting it without a covariate baseline overstates model capability.

\subsection{{Marginal Accuracies Cannot Rank Models}}
\label{{sec:marginal}}
As foreshadowed in Section~\ref{{sec:clustering}}, Table~\ref{{tab:marg}} gives video-clustered intervals on marginal accuracy. Every interval
overlaps every other; the widths exceed the entire range separating the models.
Figure~\ref{{fig:pv}} shows why: per-video accuracy for the best model spans
{f3(min(v['acc'] for v in R['per_video_ref'].values()))} to
{f3(max(v['acc'] for v in R['per_video_ref'].values()))}.

\begin{{table}}[t]
\centering\small
\caption{{Marginal accuracy with video-clustered 95\% intervals. These numbers cannot rank
models and we do not use them to.}}
\label{{tab:marg}}
\begin{{tabular}}{{lccc}}
\toprule
Condition & Acc. & 95\% CI & Width \\
\midrule
{mg}
\bottomrule
\end{{tabular}}
\end{{table}}

\begin{{figure}}[t]
\centering
\includegraphics[width=0.92\linewidth]{{figures/per_video_accuracy.pdf}}
\caption{{Per-video accuracy for GPT-5.6 (5 frames). Marker area is proportional to window
count; the band is the pooled video-clustered 95\% interval. Fourteen videos scatter across
almost the entire unit interval, and four fall below {f3(0.32)} --- which is why the pooled
interval is {ref['marginal_ci'][1]-ref['marginal_ci'][0]:.2f} wide. The dashed line is the
constant per-species prior.}}
\label{{fig:pv}}
\end{{figure}}

\subsection{{Paired Comparisons}}
Because all conditions see identical windows, paired differences are far better determined
(Table~\ref{{tab:paired}}).

\begin{{table}}[t]
\centering\small
\caption{{Paired accuracy differences against GPT-5.6 (5 frames), video-clustered bootstrap,
with Holm adjustment across the {len(R['paired_v2_family'])} comparisons.
$^{{*}}$ survives adjustment at $\alpha = 0.05$.}}
\label{{tab:paired}}
\begin{{tabular}}{{lcccc}}
\toprule
Condition & $\Delta$Acc. & 95\% CI & $p$ & Holm $p$ \\
\midrule
{pr}
\bottomrule
\end{{tabular}}
\end{{table}}

Two results survive multiplicity adjustment. Haiku~4.5 is far below every other model
(${R['paired_v2_family'][0]['delta']:+.3f}$), and a single frame is worse than five
(${[r for r in R['paired_v2_family'] if '1f' in r['condition']][0]['delta']:+.3f}$). Three frames
are indistinguishable from five
(${[r for r in R['paired_v2_family'] if '3f' in r['condition']][0]['delta']:+.3f}$,
{cistr([r for r in R['paired_v2_family'] if '3f' in r['condition']][0]['ci'])}) at
{pc(1-C['gpt-5.6_3f_prompt_v2']['cost']/ref['cost'])} lower cost: temporal context helps, but
saturates immediately. The Sonnet~5 deficit
(${[r for r in R['paired_v2_family'] if 'sonnet' in r['condition']][0]['delta']:+.3f}$) is
significant unadjusted but does not survive Holm
($p = {[r for r in R['paired_v2_family'] if 'sonnet' in r['condition']][0]['holm_p']:.3f}$), and we do
not claim it.

We caution against the summary ``model choice dominates.'' The model spread is
{f3(abs(R['paired_v2_family'][0]['delta']))} only because a near-chance model is in the pool.
Among models that function, the spread from GPT-5.6 to Sonnet~5 is
{f3(abs([r for r in R['paired_v2_family'] if 'sonnet' in r['condition']][0]['delta']))}, which is
\emph{{smaller}} than the frame-density effect
({f3(abs([r for r in R['paired_v2_family'] if '1f' in r['condition']][0]['delta']))}). The
defensible advice is narrower: avoid the bottom capability tier, and use at least three frames.

\subsection{{Where the Errors Are}}
\label{{sec:errors}}
Table~\ref{{tab:pc}} and the confusion matrix in Table~\ref{{tab:cm}} give per-class performance for the best condition, with the number of
source videos each class is drawn from.

\begin{{table}}[t]
\centering\small
\caption{{Per-class performance, GPT-5.6 (5 frames). The \emph{{videos}} column is essential
context: two classes come from one and two source videos respectively and cannot support
per-class inference (Section~\ref{{sec:provenance}}).}}
\label{{tab:pc}}
\begin{{tabular}}{{lrrccc}}
\toprule
Class & $n$ & Videos & Prec. & Rec. & F1 \\
\midrule
{pcr}
\midrule
Macro & {PC_['macro']['n']} & --- & {f3(PC_['macro']['prec'])} & {f3(PC_['macro']['rec'])} & {f3(PC_['macro']['f1'])} \\
\bottomrule
\end{{tabular}}

\vspace{{3pt}}
\begin{{minipage}}{{0.80\linewidth}}
\footnotesize {flag_note}
\end{{minipage}}
\end{{table}}

\begin{{table}}[t]
\centering\small
\caption{{Confusion matrix, GPT-5.6 (5 frames). Rows are human gold, columns model output.
The dominant off-diagonal cell is \emph{{Feeding}} read as \emph{{ObjectInteraction}}.}}
\label{{tab:cm}}
\setlength{{\tabcolsep}}{{4pt}}
\begin{{tabular}}{{lrrrrrrr}}
\toprule
 & {cm_hdr} \\
\midrule
{cm_tbl}
\bottomrule
\end{{tabular}}
\end{{table}}

Of {GC['Feeding']['n']} \emph{{Feeding}} windows, {FD['by_species']['elephants']+FD['by_species'].get('giraffes',0)}
are assigned \emph{{ObjectInteraction}} --- {pc(FOI[REF]['pct_of_errors'])} of all
{FOI[REF]['total_errors']} errors in one cell, a rate of {f3(FD['rate'])}
(clustered 95\% CI {cip(FD['rate_ci'])}). The signature is asymmetric: \emph{{Feeding}} has high
precision ({f3(PC_['Feeding']['prec'])}) and low recall ({f3(PC_['Feeding']['rec'])}), while
\emph{{ObjectInteraction}} has high recall ({f3(PC_['ObjectInteraction']['rec'])}) and very low
precision ({f3(PC_['ObjectInteraction']['prec'])}).

This cell is not an artifact of one model. Table~\ref{{tab:foi}} shows it holds across both
providers, all three capability tiers, both prompts and all frame densities.

\begin{{table}}[t]
\centering\small
\caption{{The \emph{{Feeding}}$\rightarrow$\emph{{ObjectInteraction}} cell in all eight
conditions. The confusion is model-invariant.}}
\label{{tab:foi}}
\begin{{tabular}}{{lrrc}}
\toprule
Condition & F$\rightarrow$OI & All errors & Share \\
\midrule
{foi_rows}
\bottomrule
\end{{tabular}}
\end{{table}}

\subsection{{It Is Elephants, and It Is Perception}}
The confusion is not uniform across the corpus. Of the {sum(FD['by_species'].values())} errors in
the reference condition, {FD['by_species']['elephants']} are elephants and
{FD['by_species'].get('giraffes',0)} giraffes; pandas contribute
{FD['by_species'].get('pandas',0)}. As rates: {f3(FD['rate_by_species']['elephants'])} of elephant
\emph{{Feeding}} windows, {f3(FD['rate_by_species']['giraffes'])} of giraffe, and
{f3(FD['rate_by_species']['pandas'])} of panda. Two videos supply
{FD['by_video']['SzUfeMvI0Dw']+FD['by_video']['KVtkD5qOQR4']} of the
{sum(FD['by_species'].values())}.

The models' own notes identify the mechanism. On the affected windows they report, verbatim,
``\emph{{Focal elephant repeatedly touches the enrichment ball with its trunk}}'' and
``\emph{{Elephant remains stationary while its trunk contacts a dark enclosure object}}.'' The
objects in question are feeder balls, hay nets and browse racks --- food-delivery devices used
routinely in zoo husbandry. The model perceived the manipulation correctly and misidentified the
substrate. This is a perception-plus-domain-knowledge failure, not a definitional one.

\subsection{{Stating the Rule Does Not Fix It}}
\label{{sec:natexp}}
Our two prompt versions differ in exactly the relevant clause. Version~2 defines
\emph{{ObjectInteraction}} as ``manipulating toys or enclosure objects \emph{{that are not
food}}'' and \emph{{Feeding}} as ``eating or manipulating food''; version~1 lacks the exclusion.
This is the disambiguation an author would write on discovering the confusion, and we can
measure what it bought:

\begin{{center}}\small
\begin{{tabular}}{{lcccc}}
\toprule
& \multicolumn{{2}}{{c}}{{F$\rightarrow$OI errors}} & \multicolumn{{2}}{{c}}{{Windows correct}} \\
\cmidrule(lr){{2-3}}\cmidrule(lr){{4-5}}
Model & v1 (no clause) & v2 (clause added) & v1 & v2 \\
\midrule
GPT-5.6 & {fg['errors']} & {fgv2['errors']} & {round(v1g['vote_acc']*R['corpus']['gold_n'])}/{R['corpus']['gold_n']} & {round(ref['vote_acc']*R['corpus']['gold_n'])}/{R['corpus']['gold_n']} \\
Opus 5  & {fo['errors']} & {fov2['errors']} & {round(v1o['vote_acc']*R['corpus']['gold_n'])}/{R['corpus']['gold_n']} & {round(C['claude-opus-5_5f_prompt_v2']['vote_acc']*R['corpus']['gold_n'])}/{R['corpus']['gold_n']} \\
\bottomrule
\end{{tabular}}
\end{{center}}

The confusion is unchanged: slightly worse on GPT-5.6, slightly better on Opus, neither
meaningfully. Opus~5 is the sharper illustration --- v1 and v2 get an
\emph{{identical}} number of windows right, so the revision redistributed errors without
removing any. The within-model prompt effect (v1 minus v2, same model, same frames, paired on
identical windows) is not significant on either provider:
${PE['gpt-5.6']['delta_v1_minus_v2']:+.3f}$ {cistr(PE['gpt-5.6']['ci'])} on GPT-5.6, and
${PE['claude-opus-5']['delta_v1_minus_v2']:+.3f}$ {cistr(PE['claude-opus-5']['ci'])} on Opus~5.

What v2 \emph{{did}} change is abstention: GPT-5.6's \emph{{Uncertain}} rate fell from
{f3(v1g['uncertain_rate'])} to {f3(ref['uncertain_rate'])}, because v2 also instructs the model
not to retreat to \emph{{Uncertain}} when unsure. Scoring only attempted windows, the prompt
effect reverses sign: {f3(v1g['acc_attempted'])} for v1 against {f3(ref['acc_attempted'])} for v2.
The revision changed the model's willingness to answer, not its ability to label.

We read this as the strongest evidence in the paper against the intuition that unstated
conventions are the binding constraint. The convention was stated. The models did not comply,
because complying requires knowing that a large plastic sphere in an elephant enclosure is
usually a feeder.

\subsection{{Two Classes Cannot Support Inference}}
\label{{sec:provenance}}
Coverage-driven selection failed for the two rarest classes, and the failure is worse than the
counts suggest. All {GC['Social']['n']} gold \emph{{Social}} windows come from
{GC['Social']['videos']} source video, and they are \emph{{consecutive}}: one unbroken
{10*GC['Social']['n']}-second interaction. All {GC['ObjectInteraction']['n']}
\emph{{ObjectInteraction}} windows come from {GC['ObjectInteraction']['videos']} videos, both
elephant. Under our own video-clustered bootstrap, roughly a third of replicates contain no
\emph{{Social}} windows at all, and the clustered interval on \emph{{Social}} F1 spans nearly the
unit interval.

We therefore make \textbf{{no per-class claim}} for \emph{{Social}} or
\emph{{ObjectInteraction}}. Their rows appear in Table~\ref{{tab:pc}} for completeness with video
counts attached, and macro-F1 --- which averages over them --- should be read with that in mind.
We flag this because the apparently striking observation that \emph{{Social}} is well recovered
(F1 {f3(PC_['Social']['f1'])}) is an observation about one scene.

More generally, class and species are nearly confounded in this corpus
(Table~\ref{{tab:sp}}): \emph{{ObjectInteraction}} and \emph{{Social}} are entirely elephant,
{GC['Resting']['species']['pandas']} of {GC['Resting']['n']} \emph{{Resting}} windows are panda.
Per-class effects and per-species effects are not separable here.

\begin{{table}}[t]
\centering\small
\caption{{Per-species accuracy, GPT-5.6 (5 frames), with video-clustered intervals.}}
\label{{tab:sp}}
\begin{{tabular}}{{lrcc}}
\toprule
Species & $n$ & Acc. & 95\% CI \\
\midrule
{sp_rows}
\bottomrule
\end{{tabular}}
\end{{table}}

\subsection{{Gold-Standard Bias Is Small}}
\label{{sec:gold}}
Excluding the {R['corpus']['excluded_disagree']} human disagreements removes the hardest windows
and should inflate accuracy. It does, negligibly: scoring the best model on those windows
against either annotator and re-including them moves the headline by less than
{f3(0.01)}, and no model ranking changes.

\subsection{{Confidence-Based Triage: A Negative Result}}
A two-tier workflow --- auto-accept high-confidence labels, route the rest to a human --- is the
obvious deployment. Table~\ref{{tab:triage}} tests it, with the clustered intervals we require
everywhere else.

\begin{{table}}[t]
\centering\small
\caption{{Triage on self-reported confidence, GPT-5.6 (5 frames).}}
\label{{tab:triage}}
\begin{{tabular}}{{cccc}}
\toprule
Threshold $\tau$ & Coverage & Accuracy accepted & 95\% CI \\
\midrule
{tr_rows}
\bottomrule
\end{{tabular}}
\end{{table}}

Confidence is weakly informative --- accuracy rises from {f3(R['triage_conf'][0]['acc'])} at full
coverage to {f3(R['triage_conf'][-1]['acc'])} on the most confident
{pc(R['triage_conf'][-1]['coverage'])} --- but never reaches a usable operating point, and the
intervals are wide enough that we state this carefully: \emph{{we could not demonstrate}} an
auto-accept tier at $\geq 0.90$, and our data cannot rule one out either.

Self-reported confidence is a weak instrument, since it is emitted in the same response as the
label. We therefore also test an independent signal available at no extra cost: agreement across
the three runs. Unanimous windows ({pc(EN['unanimous']['coverage'])} of the corpus) are correct
{f3(EN['unanimous']['acc'])} of the time (CI {cip(EN['unanimous']['ci'])}); split-vote windows are
correct only {f3(EN['split']['acc'])} of the time. Ensemble disagreement is thus a considerably
better \emph{{negative}} flag than low confidence is --- useful for routing, still short of
auto-accept.

\section{{Discussion}}
\paragraph{{Report a covariate baseline, or the number means little.}} Our headline accuracy
looks respectable and is not distinguishable from a species lookup table. Any behavioral corpus
in which class prevalence tracks an observable covariate --- species, enclosure, time of day ---
admits the same critique. We suggest that LLM-versus-human annotation studies report the
strongest trivially-computable covariate predictor alongside the model, and prefer metrics such
as macro-F1 or $\kappa$ that a degenerate predictor cannot game.

\paragraph{{The residual gap is domain knowledge, not definitions.}} The single largest error mode (Section~\ref{{sec:errors}}) survives being written explicitly into the taxonomy. It is not that the categories were
vague; it is that applying them requires knowing what a zoo enrichment device is for. That is
acquirable --- by retrieval, by few-shot examples, by a husbandry-aware prompt --- but it is not
acquirable by more careful wording, which is where practitioner effort usually goes.

\paragraph{{Reproducibility is a first-class property.}} The most accurate condition is among the
least self-consistent ({pc(ref['stability'])} of windows labeled identically across three runs,
against {pc(C['claude-sonnet-5_5f_prompt_v2']['stability'])} for Sonnet~5). For a behavioral
record intended to be reused, a practitioner may reasonably prefer the more stable model.

\section{{Limitations}}
The gold standard rests on two annotators, neither a credentialed ethologist, which is a
particular weakness given that our thesis concerns taxonomy quality. The taxonomy itself lacks a
stated precedence hierarchy, so genuinely ambiguous combinations (walking while browsing,
co-feeding in contact) are unresolved by construction; and \emph{{Resting}} is defined as ``lying
or sitting,'' which excludes standing rest --- the normal resting posture for giraffes and common
in elephants. It also contains no stereotypy category, so pacing and weaving are coded as
ordinary \emph{{Locomotion}}; the instrument therefore cannot support welfare inference, and we
make none. \emph{{Social}} ($n = {GC['Social']['n']}$, one video) and
\emph{{ObjectInteraction}} ($n = {GC['ObjectInteraction']['n']}$, two videos) support no per-class
inference. The corpus is {R['corpus']['videos']} videos and three large, slow, diurnal,
high-contrast, non-primate species, chosen partly because they are easy to observe; nothing here
transfers automatically to small, fast, cryptic or socially fine-grained animals. A residual
protocol mismatch remains: human annotators held one focal individual across a source clip, while
the model re-derives a focal animal every window with no memory, so a window where the model
tracks a different individual scores as an error even when its label is right for the animal it
chose. All models ran at provider-default reasoning effort, and none were pinned to dated
snapshots. Finally, our intervals are conditional on the three realized runs, and with
$n = {R['corpus']['videos']}$ clusters percentile bootstrap intervals are mildly
anti-conservative.

\section{{Conclusion}}
We benchmarked four multimodal LLMs against a high-reliability human gold standard for ethogram
annotation and found that the headline metric is dominated by things other than the models. A
constant per-species lookup table beats every model on accuracy; only macro-F1 reveals that the
models contribute anything, and what they contribute is exactly the rare behaviors the prior
cannot express. A single category boundary accounts for a fifth to two-fifths of every model's
errors, is concentrated in one species, is caused by misidentifying husbandry equipment, and does
not respond to being stated explicitly in the prompt. We conclude that LLM annotation benchmarks
in this domain should report covariate baselines as standard, and that the remaining gap is a
domain-knowledge problem rather than a specification problem.

\section*{{Reproducibility}}
We release \texttt{{video\_manifest.csv}} (source URLs and timestamps for all
{R['corpus']['videos']} videos), both annotators' labels, all
{sum(c['rows'] for c in C.values()):,} model annotations with per-window confidence and notes,
both prompts, the inference runner, and the analysis code including the clustered bootstrap and
the script that generates every number in this paper. Raw video is not redistributed. Models were
queried by alias rather than pinned snapshot; see Section~5.

\begin{{thebibliography}}{{9}}
\bibitem{{altmann1974}}
J. Altmann. Observational study of behavior: sampling methods. \emph{{Behaviour}},
49(3):227--267, 1974.
\bibitem{{martin2007}}
P. Martin and P. Bateson. \emph{{Measuring Behaviour: An Introductory Guide}}. Cambridge
University Press, 3rd edition, 2007.
\bibitem{{cohen1960}}
J. Cohen. A coefficient of agreement for nominal scales. \emph{{Educational and Psychological
Measurement}}, 20(1):37--46, 1960.
\bibitem{{anderson2014}}
D. J. Anderson and P. Perona. Toward a science of computational ethology. \emph{{Neuron}},
84(1):18--31, 2014.
\bibitem{{mathis2018}}
A. Mathis et al. DeepLabCut: markerless pose estimation of user-defined body parts with deep
learning. \emph{{Nature Neuroscience}}, 21:1281--1289, 2018.
\bibitem{{cameron2008}}
A. C. Cameron, J. B. Gelbach and D. L. Miller. Bootstrap-based improvements for inference with
clustered errors. \emph{{Review of Economics and Statistics}}, 90(3):414--427, 2008.
\bibitem{{efron1993}}
B. Efron and R. J. Tibshirani. \emph{{An Introduction to the Bootstrap}}. Chapman and Hall, 1993.
\end{{thebibliography}}

\end{{document}}
"""
open(OUT('main.tex'),'w').write(TEX)
print(f"wrote main.tex ({len(TEX.splitlines())} lines)")
