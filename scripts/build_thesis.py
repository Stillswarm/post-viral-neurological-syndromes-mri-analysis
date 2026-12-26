#!/usr/bin/env python3
"""Fill the IIIT Ranchi B.Tech thesis template with the project report (two passes: the
first pass renders a PDF so the table of contents can carry real page numbers)."""
import copy, re, subprocess, sys, tempfile
from pathlib import Path
import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH as AL, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, Inches, Emu
import report_content as C

TEMPLATE = "templates/BTech_Thesis_Format.docx"
OUT = "report/BTech_Minor_Project_Report.docx"
FIG = Path("presentation/figures")
TITLE = C.TITLE

# ---------------------------------------------------------------- content
def content():
    """Return {chapter: [blocks]}.  Blocks: h, p, b, eq, fig, tbl, code."""
    F = lambda n: str(FIG / n)
    ch = {}
    ch[1] = [
        ("h", "1.1", "Motivation"),
        ("p", "Many people who recover from a viral infection such as COVID-19 continue to report memory lapses, slowed thinking and difficulty concentrating for months. This cluster of symptoms, often called “brain fog”, is part of what is now described as post-COVID condition or long COVID [8], [9]. The symptoms are real and disabling, but they are hard to measure: self-reported complaints do not always match what is found on cognitive testing, and tests such as the Montreal Cognitive Assessment (MoCA) [10] take clinician time and depend on the patient’s effort on the day."),
        ("p", "Magnetic resonance imaging (MRI) offers an objective window into the brain. Recent studies report subtle tissue changes in patients with post-COVID symptoms, including changes in diffusion-based microstructure measures [3], [4]. If a small set of image-derived measurements could flag patients who are likely to have impaired cognition, clinicians could prioritise them for full assessment and follow-up. This project asks, at a modest scale, how far such a data-driven screening idea can be taken with a public dataset and a simple, interpretable model."),
        ("h", "1.2", "Objectives of the Project"),
        ("b", "Study the literature on MRI findings and machine learning for post-viral (post-COVID) cognitive impairment."),
        ("b", "Audit a public post-COVID MRI dataset and define a clear, reproducible screening task (MoCA < 26)."),
        ("b", "Train a small, regularised and interpretable classifier on a pre-specified set of MRI-derived features and evaluate it with repeated cross-validation, threshold selection and calibration checks."),
        ("b", "Provide a runnable demonstration (Google Colab notebook) that trains the model and predicts on sample inputs."),
        ("b", "State honestly what the data can and cannot support, and list what is needed to extend the work to prediction of later cognitive outcomes."),
        ("h", "1.3", "Organisation of the Report"),
        ("p", "Chapter 2 surveys related work. Chapter 3 describes the dataset, features, model and evaluation design. Chapter 4 presents the experiments, results and discussion. Chapter 5 concludes the report and lists future scope. The code, reports and Colab notebook are available in the project repository (see Annexure)."),
    ]
    ch[2] = [
        ("h", "2.1", "Post-Viral Neurological Syndromes and Cognition"),
        ("p", "Post-acute COVID-19 syndrome affects several organ systems, and neurological and cognitive symptoms are among the most frequently reported [8]. Reviews of long COVID summarise the proposed mechanisms, including persistent inflammation, vascular and blood–brain-barrier effects and immune dysregulation, but also note the lack of validated biomarkers [9]. Evidence is concentrated on SARS-CoV-2; whether the findings transfer to other viral illnesses has to be tested separately."),
        ("h", "2.2", "MRI Findings at Group Level"),
        ("p", "Douaud et al. compared brain scans of UK Biobank participants before and after infection (785 participants) and found greater loss of grey-matter thickness and more average cognitive decline in the infected group [3]. Hosp et al. used diffusion microstructure imaging (DMI) in 89 post-COVID patients and related the microstructure measures to cognitive impairment, olfactory dysfunction and fatigue [4]; their public data underlie the present project. Greene et al. reported blood–brain-barrier disruption and systemic inflammation in long-COVID patients with cognitive impairment [5], and Seo et al. linked cognitive impairment in 269 infected participants to regional MRI and biomarker differences [1]. Hedström et al. examined brain connectivity in relation to cognitive function after mild infection [6]."),
        ("h", "2.3", "Machine Learning Approaches"),
        ("p", "Rau et al. used diffusion features to classify current post-COVID condition in 127 infected participants, reporting an AUROC of 0.95 on a small test group [2]. Their target is the diagnosis of the condition, not the level of cognition. Walders et al. modelled post-COVID condition over three years using clinical, neuropsychological and fluid markers [7]. The DMI method used for the features in this project is described by Reisert et al. [11]. For the learning algorithms we rely on regularised logistic regression [13], [14] as implemented in scikit-learn [12], which is well suited to small samples and gives interpretable coefficients."),
        ("tbl", "Table 2.1", "Summary of related work", ["Ref.", "Study", "Data / method", "Main finding", "Limitation"],
            [[f"[{r[0]}]", r[1], r[2], r[3], r[4]] for r in C.LIT], [0.45, 1.1, 1.8, 1.9, 1.6]),
        ("h", "2.4", "Research Gap"),
        ("p", "The studies above establish that post-COVID cognitive problems are associated with measurable brain changes, mostly at the level of groups. Three gaps remain: (i) MRI and cognition are usually measured at the same visit, so evidence for forecasting later cognition is scarce; (ii) cohorts are small and single-centre, so performance outside the study is unknown; and (iii) the outcome definitions differ (diagnosis of post-COVID condition, brain fog, or objective cognitive deficit). This project addresses the first step in a controlled manner: a transparent screening pilot for concurrent cognitive impairment, with the limits clearly reported."),
    ]
    ch[3] = [
        ("h", "3.1", "Objective"),
        ("p", "Given six whole-brain MRI diffusion measures x ∈ ℝ⁶ for a post-COVID patient, estimate the probability that the patient has impaired cognition at the time of the scan, defined as MoCA < 26 (the cut-off used by the data source and a widely used screening threshold [10]). Formally, y = 1 if MoCA < 26 and y = 0 otherwise, and the model estimates P(y = 1 | x). This is a concurrent screening task. Predicting cognition at a later visit would require paired baseline-MRI and follow-up-cognition data, which the public dataset does not contain."),
        ("h", "3.2", "Methodology and Design"),
        ("p", "The workflow is shown in Figure 3.1: the public workbook is audited, the post-COVID patients with a MoCA score are selected, six pre-specified features are standardised, and a regularised logistic-regression model outputs the risk of MoCA < 26."),
        ("fig", "Figure 3.1", "Pipeline of the proposed screening model", F("pipeline.png"), 6.3),
        ("h", "3.2.1", "Dataset"),
        ("p", "The data come from Hosp et al. [15], published on Dryad (doi:10.5061/dryad.kkwh70s9g) and mirrored on Zenodo; the workbook checksum was verified (SHA-256 d5488983…24b9af). It holds 173 participants imaged about nine months after infection: 89 post-COVID-condition patients (PCC), 38 unimpaired post-COVID controls and 46 healthy non-COVID controls. Four sheets (demographic/clinical, DMI, FreeSurfer morphometry and a combined sheet with 701 fields) were checked row by row and agree. Raw scans are not included; the file provides extracted features."),
        ("p", "MoCA is missing for 47 of 173 records (all healthy controls and one PCC patient). Among PCC patients, 36 have MoCA < 26 and 52 have MoCA ≥ 26, giving the n = 88 labelled records used for modelling (41 % positive). The workbook has no participant identifier, so subject-level split checks are not possible; the source describes one scan per participant."),
        ("h", "3.2.2", "Features"),
        ("p", "With only 88 labelled records, an unconstrained model over 701 fields would overfit. Six whole-brain DMI measures were therefore fixed in advance (Table 3.1). DMI decomposes the diffusion signal of brain tissue into extra-neurite, intra-neurite and cerebrospinal-fluid (CSF) volume fractions [11]. MoCA itself is used only to build the label and is never a predictor."),
        ("tbl", "Table 3.1", "Pre-specified DMI input features", ["Column name", "Meaning"],
            [[f[0], f[1]] for f in C.FEATURES], [2.2, 4.4]),
        ("h", "3.2.3", "Model"),
        ("p", "Each feature is z-scored using statistics from the training data only, x̃ⱼ = (xⱼ − μⱼ)/σⱼ. The classifier is L2-regularised logistic regression:"),
        ("eq", "P(y = 1 | x) = σ(wᵀx̃ + b),     σ(z) = 1 / (1 + e⁻ᶻ)"),
        ("eq", "min over w, b:   −Σᵢ [ yᵢ log pᵢ + (1 − yᵢ) log(1 − pᵢ) ]  +  (1 / 2C) ‖w‖²,     C = 1"),
        ("p", "The ridge penalty shrinks the weights and limits overfitting in this small-sample setting. No hyperparameters were tuned. The coefficient of each standardised feature indicates the direction and relative strength of its association with the label, so the model is directly interpretable."),
        ("h", "3.2.4", "Evaluation Protocol and Metrics"),
        ("p", "Performance is estimated with stratified 5-fold cross-validation repeated 10 times (50 held-out folds, fixed seed 2026). Preprocessing is fitted inside each training fold to avoid leakage. Reported metrics are:"),
        ("b", "ROC-AUC: probability that a randomly chosen positive record receives a higher score than a random negative one (0.5 = chance)."),
        ("b", "Sensitivity = TP / (TP + FN) and specificity = TN / (TN + FP) at threshold 0.5; balanced accuracy = (sensitivity + specificity) / 2."),
        ("b", "Brier score = (1/N) Σ (pᵢ − yᵢ)², compared with the majority-class reference; and expected calibration error over four probability bins."),
        ("p", "Three comparators are included: a majority-class reference, an age/sex-only model and a DMI + age/sex model."),
        ("h", "3.2.5", "Threshold Selection and Calibration"),
        ("p", "A screening test is usually tuned for high sensitivity. We therefore ran a nested cross-validation: on each outer training fold, 4-fold cross-validated probabilities are used to choose the highest threshold that reaches at least 0.80 sensitivity, and that threshold is then applied to the untouched outer test fold. The 0.80 target is an analysis choice, not a clinical requirement."),
        ("h", "3.2.6", "Implementation and Demonstration"),
        ("p", "The code is written in Python with pandas, scikit-learn and joblib. The script scripts/demo.py downloads the dataset, trains the model on all 88 labelled records, saves it, and predicts on sample inputs; notebooks/demo_colab.ipynb runs the same steps on Google Colab. Because participant-level data must not be redistributed in the repository, the sample inputs are constructed from the cohort mean and standard deviation of each feature (mean, mean − 1.5 SD and mean + 1.5 SD)."),
    ]
    ch[4] = [
        ("h", "4.1", "Simulation Setup"),
        ("p", "All experiments ran on a CPU (local machine and Google Colab) with Python 3, scikit-learn and pandas. Each experiment is deterministic given the seed 2026. Training a model takes well under a second, so the full 50-fold evaluation completes in seconds. The experiments use n = 88 labelled post-COVID records with six DMI features (Chapter 3)."),
        ("h", "4.2", "Baseline Comparison"),
        ("p", "Table 4.1 and Figure 4.1 compare the four models. The six-feature DMI model reaches a ROC-AUC of 0.554 ± 0.120 (mean ± standard deviation across folds). This is only marginally above chance and well within the fold-to-fold variation. Age and sex alone give 0.420, and adding them to the DMI features lowers the mean AUC to 0.495. At the fixed 0.5 threshold the DMI model detects only about one third of impaired patients (sensitivity 0.323) and its Brier score (0.249) is slightly worse than the majority-class reference (0.242)."),
        ("tbl", "Table 4.1", "Cross-validated performance (5-fold × 10 repeats, mean ± SD)", ["Model", "ROC-AUC", "Balanced acc.", "Sensitivity", "Specificity", "Brier"],
            [list(r) for r in C.RESULTS], [1.35, 1.0, 1.0, 1.0, 1.0, 1.0]),
        ("fig", "Figure 4.1", "ROC-AUC of the compared models (error bars: fold SD; dashed line: chance)", F("model_comparison.png"), 4.4),
        ("h", "4.3", "Threshold Selection and Calibration"),
        ("p", "The nested procedure selected thresholds of 0.275 ± 0.037. It reached the requested sensitivity (0.816 ± 0.166) but specificity fell to 0.137 ± 0.130, so most unimpaired patients would be flagged (Table 4.2, Figure 4.2). Calibration in the large was acceptable (mean predicted risk exceeded the observed rate by 0.009), but the four-bin expected calibration error of 0.082 and the low discrimination show that the predicted probabilities should not be read as reliable risks."),
        ("tbl", "Table 4.2", "Nested threshold selection and calibration (5-fold × 10 repeats)", ["Measure", "Mean ± SD"],
            [["Selected threshold", "0.275 ± 0.037"], ["Outer-fold sensitivity", "0.816 ± 0.166"], ["Outer-fold specificity", "0.137 ± 0.130"],
             ["Outer-fold balanced accuracy", "0.477 ± 0.080"], ["Outer-fold ROC-AUC", "0.554 ± 0.120"], ["Brier score (pooled out-of-fold)", "0.249 ± 0.008"],
             ["Mean predicted − observed rate", "+0.009 ± 0.006"], ["Four-bin expected calibration error", "0.082 ± 0.023"]], [3.6, 2.6]),
        ("fig", "Figure 4.2", "Sensitivity–specificity trade-off: fixed threshold versus threshold tuned for 0.80 sensitivity", F("threshold_tradeoff.png"), 4.4),
        ("h", "4.4", "Demonstration on Sample Inputs"),
        ("p", "The model trained on all 88 records was applied to three sample inputs (Table 4.3). The probability increases from 0.298 to 0.404 to 0.520 as the feature values move from −1.5 SD to the cohort average to +1.5 SD, which shows the expected direction of the learned weights. Only the last sample crosses the 0.5 threshold. Table 4.4 lists the learned coefficients on the standardised features; the largest are for the white-matter CSF fraction (+0.405) and the grey-matter intra-neurite fraction (+0.252)."),
        ("tbl", "Table 4.3", "Predictions on sample inputs (scripts/demo.py)", ["Sample input", "Risk of MoCA < 26", "Flag"],
            [list(r) for r in C.SAMPLES], [2.8, 1.8, 1.8]),
        ("tbl", "Table 4.4", "Learned coefficients (standardised features; intercept −0.388)", ["Feature", "Coefficient"],
            [[f[1], f[2]] for f in C.FEATURES], [4.0, 1.6]),
        ("h", "4.5", "Discussion"),
        ("p", "The results are consistent with the literature that MRI differences between patient groups are modest and that individual-level prediction is hard [2], [3], [4]. Several reasons likely explain the near-chance performance: whole-brain average features discard the regional information that most findings rely on; n = 88 gives very noisy estimates (fold SD ≈ 0.12); and the label is a coarse threshold on a test score. A model that reaches high sensitivity only by flagging almost everyone is not useful for screening, so we do not claim clinical value."),
        ("p", "The value of the work lies in the reproducible pipeline: a documented data audit, leakage-safe evaluation, an honest negative baseline, and a runnable demonstration that can be reused when better data become available."),
        ("h", "4.6", "Limitations"),
        ("b", "Small, single-centre, cross-sectional dataset; no independent external validation."),
        ("b", "No participant identifier, so subject-level separation of folds cannot be verified."),
        ("b", "MoCA < 26 is a screening label, not a diagnosis; one PCC record lacks a score."),
        ("b", "Fold standard deviations come from overlapping resamples and are not confidence intervals."),
        ("b", "The sample inputs in the demonstration are synthetic and illustrate the pipeline only."),
    ]
    ch[5] = [
        ("h", "5.1", "Conclusion of Work"),
        ("p", "This project built an end-to-end, reproducible workflow for MRI-based cognitive screening in post-COVID patients: literature review, dataset audit, a six-feature regularised logistic-regression model, repeated cross-validation, a nested threshold and calibration study, and a Google Colab demonstration that trains the model and predicts on sample inputs. The honest result is that six whole-brain DMI measures give a ROC-AUC of about 0.55, close to chance, so the model is a demonstration of the method and not a clinical tool. The negative result is itself informative: it shows that more detailed features and larger, independent, longitudinal data are needed before MRI-based prediction of cognition can be claimed."),
        ("h", "5.2", "Future Scope"),
        ("b", "Use regional features (for example FreeSurfer cortical thickness and volumes) with elastic-net or LASSO feature selection, and try tree ensembles with SHAP-based explanations."),
        ("b", "Obtain paired baseline-MRI and follow-up-cognition data (for example the Geneva COVID-COG cohort, subject to its data-use contract) to predict later cognitive scores, adjusting for baseline cognition."),
        ("b", "Validate on an independent cohort with participant-level held-out splits fixed in advance."),
        ("b", "Agree the operating threshold with clinicians and evaluate the cost of false alarms."),
        ("b", "Test whether the approach transfers to other post-viral syndromes."),
    ]
    return ch

# ---------------------------------------------------------------- docx helpers
def runs_text(p, text):
    if p.runs:
        p.runs[0].text = text
        for r in p.runs[1:]:
            r._r.getparent().remove(r._r)
    else:
        p.add_run(text)

def remove(el):
    el.getparent().remove(el)

def para_after(anchor, doc):
    p = doc.add_paragraph()
    anchor.addnext(p._p)
    return p, p._p

def fmt(p, size=12, bold=False, italic=False, align=AL.JUSTIFY, before=0, after=6, line=1.25, indent=None, keep=False):
    f = p.paragraph_format
    f.alignment = align; f.space_before = Pt(before); f.space_after = Pt(after); f.line_spacing = line
    if indent is not None: f.left_indent = Inches(indent)
    if keep: f.keep_with_next = True
    for r in p.runs:
        r.font.size = Pt(size); r.font.bold = bold; r.font.italic = italic

def set_cell(cell, text, size=10, bold=False, align=AL.LEFT):
    cell.text = ""
    p = cell.paragraphs[0]; r = p.add_run(text); r.font.size = Pt(size); r.font.bold = bold
    p.alignment = align; p.paragraph_format.space_after = Pt(0)

def shade(cell, color):
    tcPr = cell._tc.get_or_add_tcPr(); sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), color); tcPr.append(sh)

def borders(tbl):
    tblPr = tbl._tbl.tblPr; b = OxmlElement("w:tblBorders")
    for k in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{k}"); e.set(qn("w:val"), "single"); e.set(qn("w:sz"), "4"); e.set(qn("w:color"), "808080"); b.append(e)
    tblPr.append(b)

def add_blocks(doc, anchor, blocks, headings):
    """Insert content blocks after the anchor element."""
    cur = anchor
    for blk in blocks:
        kind = blk[0]
        if kind == "h":
            p, cur = para_after(cur, doc); p.add_run(f"{blk[1]}  {blk[2]}")
            top = blk[1].count(".") == 1
            fmt(p, 13 if top else 12, bold=True, italic=not top, align=AL.LEFT, before=10, after=4, keep=True)
            headings.append((blk[1], blk[2], p))
        elif kind == "p":
            p, cur = para_after(cur, doc); p.add_run(blk[1]); fmt(p)
        elif kind == "b":
            p, cur = para_after(cur, doc); p.add_run("•\t" + blk[1]); fmt(p, after=3)
            p.paragraph_format.left_indent = Inches(0.4); p.paragraph_format.first_line_indent = Inches(-0.25)
        elif kind == "eq":
            p, cur = para_after(cur, doc); p.add_run(blk[1]); fmt(p, 12, italic=True, align=AL.CENTER, before=4, after=6)
        elif kind == "code":
            for line in blk[1].splitlines():
                p, cur = para_after(cur, doc); r = p.add_run(line if line else " "); r.font.name = "Courier New"
                fmt(p, 8.5, align=AL.LEFT, after=0, line=1.0); r.font.name = "Courier New"
        elif kind == "fig":
            p, cur = para_after(cur, doc); p.add_run().add_picture(blk[3], width=Inches(blk[4])); p.alignment = AL.CENTER
            p.paragraph_format.keep_with_next = True; p.paragraph_format.space_before = Pt(6)
            c, cur = para_after(cur, doc); c.add_run(f"{blk[1]}: {blk[2]}"); fmt(c, 11, bold=True, align=AL.CENTER, after=10)
            headings.append(("FIG", f"{blk[1]}", c, blk[2]))
        elif kind == "tbl":
            _, no, cap, hdr, rows, widths = blk
            c, cur = para_after(cur, doc); c.add_run(f"{no}: {cap}"); fmt(c, 11, bold=True, align=AL.CENTER, before=8, after=4, keep=True)
            headings.append(("TBL", no, c, cap))
            t = doc.add_table(rows=1 + len(rows), cols=len(hdr)); borders(t)
            for j, h in enumerate(hdr):
                set_cell(t.cell(0, j), h, 10, True, AL.CENTER); shade(t.cell(0, j), "D9E2F3")
            for i, row in enumerate(rows, 1):
                for j, v in enumerate(row):
                    set_cell(t.cell(i, j), v, 9.5 if len(hdr) > 3 else 10.5)
            t.autofit = False
            k = 6.8 / sum(widths)
            for row in t.rows:
                for j, w in enumerate(widths):
                    row.cells[j].width = Inches(w * k)
            for j, w in enumerate(widths): t.columns[j].width = Inches(w * k)
            for row in t.rows[:-1]:
                for cell in row.cells:
                    for q in cell.paragraphs: q.paragraph_format.keep_with_next = True
            cur.addnext(t._tbl); cur = t._tbl
            sp, cur = para_after(cur, doc); fmt(sp, 6, after=4)
    return cur

def tab_line(doc, anchor, text, page, indent=0.0, bold=False):
    p, el = para_after(anchor, doc)
    p.add_run(f"{text}\t{page}")
    fmt(p, 12, bold=bold, align=AL.LEFT, after=2, line=1.15, indent=indent)
    width = doc.sections[0].page_width - doc.sections[0].left_margin - doc.sections[0].right_margin
    p.paragraph_format.tab_stops.add_tab_stop(width, WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
    return el

def page_break_before(p):
    p.paragraph_format.page_break_before = True

def add_footer_page_number(doc):
    f = doc.sections[0].footer
    p = f.paragraphs[0]; p.alignment = AL.CENTER
    for typ, txt in (("begin", None), (None, " PAGE "), ("end", None)):
        r = p.add_run()
        if typ:
            e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), typ)
        else:
            e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = txt
        r._r.append(e)

# ---------------------------------------------------------------- build
def build(pages):
    doc = docx.Document(TEMPLATE)
    P = list(doc.paragraphs)
    T = list(doc.tables)

    def find(prefix, start=0, last=False):
        hits = [P[i] for i in range(start, len(P)) if P[i].text.strip().startswith(prefix)]
        if not hits: raise KeyError(prefix)
        return hits[-1] if last else hits[0]

    # ---- cover
    runs_text(P[0], TITLE); fmt(P[0], 16, bold=True, italic=False, align=AL.CENTER, after=10)
    p_dept = find("(Department of"); runs_text(p_dept, f"({C.DEPARTMENT})")
    p_spec = find("(Embedded Systems"); runs_text(p_spec, f"({C.SPECIALIZATION})")
    pn, pr = find("(Name of Student)"), find("(Registration No.)")
    (n1, e1), (n2, e2) = C.STUDENTS
    n2p, r2p = copy.deepcopy(pn._p), copy.deepcopy(pr._p)
    pr._p.addnext(n2p); n2p.addnext(r2p)
    runs_text(pn, n1); runs_text(pr, f"({e1})")
    from docx.text.paragraph import Paragraph
    runs_text(Paragraph(n2p, pn._parent), n2); runs_text(Paragraph(r2p, pn._parent), f"({e2})")
    s1 = find("Name 1"); runs_text(s1, C.SUPERVISOR)
    runs_text(find("(Designation, Name of Company)"), "(Faculty Advisor, IIIT Ranchi)")
    s2 = find("Name 2")
    for el in (s2._p, find("(Designation, Department)")._p): remove(el)

    blanks = [q for q in P[:36] if not q.text.strip() and not q._p.xpath('.//w:drawing') and not q._p.xpath('.//w:pict')]
    for q in blanks[-4:-1]: remove(q._p)

    # ---- declaration
    runs_text(find("Name:"), "Name: " + " and ".join(n for n, _ in C.STUDENTS))
    runs_text(find("Roll No.:"), "Roll No.: " + ", ".join(e for _, e in C.STUDENTS))

    page_break_before(find('CANDIDATE DECLARATION')); page_break_before(find('CERTIFICATE'))
    # ---- certificate
    cert = find("This is to certify")
    for r in cert.runs:
        t = r.text
        if t == "Thesis Title": r.text = TITLE
        elif t == "Name of Candidate": r.text = " and ".join(f"{n} ({e})" for n, e in C.STUDENTS)
        elif t.startswith("is an authentic record"): r.text = "is an authentic record of the research work done by them "
        elif t == "/her ": r.text = ""
        elif t == "xxxxxxx ": r.text = "__________ "
        elif t == "xxxxxxx": r.text = "__________"
        elif t == "Name of Supervisor": r.text = C.SUPERVISOR

    # ---- abstract
    abs_h = find("ABSTRACT"); ack_h = find("ACKNOWLEDGEMENT"); toc_h = find("TABLE OF CONTENTS")
    for el in [p._p for p in P[P.index(abs_h) + 1:P.index(ack_h)]]: remove(el)
    abstract = [
        "Persistent cognitive symptoms after viral infection, commonly called “brain fog”, are difficult to measure objectively, and cognitive testing is time-consuming. This project investigates whether a small set of MRI-derived measurements can screen for impaired cognition in patients with post-COVID condition.",
        "Using the public Hosp et al. dataset (88 post-COVID patients with a MoCA score; 36 with MoCA < 26), we audited the data and trained an L2-regularised logistic-regression model on six pre-specified whole-brain diffusion microstructure (DMI) features. Performance was estimated with stratified 5-fold cross-validation repeated ten times, followed by a nested threshold-selection and calibration study.",
        "The model reached a ROC-AUC of 0.554 ± 0.120, close to chance, and a threshold tuned for 0.80 sensitivity gave a specificity of only 0.14. The model is therefore presented as a demonstration of a reproducible, leakage-safe pipeline, not as a clinical tool. A Google Colab notebook trains the model and predicts on sample inputs. Because the dataset is cross-sectional, prediction of later cognitive outcomes remains future work and requires paired baseline-MRI and follow-up-cognition data with independent validation.",
        "Keywords: post-COVID condition, brain MRI, diffusion microstructure imaging, cognitive screening, logistic regression, MoCA.",
    ]
    cur = abs_h._p
    for t in abstract:
        p, cur = para_after(cur, doc); p.add_run(t); fmt(p, 12, after=8)
    page_break_before(ack_h)
    # ---- acknowledgement
    for el in [p._p for p in P[P.index(ack_h) + 1:P.index(toc_h) - 1]]: remove(el)
    cur = ack_h._p
    for t in ["We express our sincere gratitude to our faculty advisor, " + C.SUPERVISOR + ", for his guidance, encouragement and valuable feedback throughout this project.",
              "We thank the Indian Institute of Information Technology Ranchi for providing the opportunity and the facilities to carry out this work, and the authors of the public dataset used here for making their data openly available.",
              "Finally, we thank our families and friends for their constant support."]:
        p, cur = para_after(cur, doc); p.add_run(t); fmt(p, 12, after=8, line=1.5)

    # ---- chapters
    chapter_hdr = [find("CHAPTER 1")]
    heads = [p for p in P if p.style.name == "Header" and p.text.strip().startswith("CHAPTER")]
    refs_h = [p for p in P if p.text.strip() == "REFERENCES"][-1]
    titles = {1: "INTRODUCTION", 2: "LITERATURE SURVEY", 3: "DESIGN AND METHODOLOGY", 4: "SIMULATION RESULTS AND DISCUSSION", 5: "CONCLUSION AND FUTURE SCOPE"}
    ch = content(); headings = []
    for n, h in enumerate(heads, 1):
        idx = P.index(h); nxt = P.index(heads[n]) if n < len(heads) else P.index(refs_h)
        title_p = None
        for q in P[idx + 1:nxt]:
            if q.text.strip() and title_p is None: title_p = q; continue
            if title_p is not None or not q.text.strip(): remove(q._p)
        runs_text(h, f"CHAPTER {n}"); runs_text(title_p, titles[n])
        page_break_before(h); h.paragraph_format.space_after = Pt(6)
        for r in h.runs + title_p.runs: r.font.bold = True
        title_p.paragraph_format.space_after = Pt(10)
        headings.append((f"C{n}", titles[n], h))
        add_blocks(doc, title_p._p, ch[n], headings)

    # ---- references
    page_break_before(refs_h)
    ref_i = P.index(refs_h)
    end = [p for p in P if p.text.strip().startswith("ANNEXURES")][0]
    for q in P[ref_i + 1:P.index(end)]: remove(q._p)
    cur = refs_h._p
    groups = [("Journal / Conference Papers", range(1, 13)), ("Reference / Hand Books", range(13, 15)), ("Web / Datasets", range(15, 16))]
    for g, rng in groups:
        p, cur = para_after(cur, doc); r = p.add_run(g); fmt(p, 12, italic=True, bold=True, align=AL.LEFT, before=8, after=4)
        for i in rng:
            p, cur = para_after(cur, doc); p.add_run(f"[{i}] {C.REFS[i-1]}"); fmt(p, 11, after=4, line=1.15)
            p.paragraph_format.left_indent = Inches(0.45); p.paragraph_format.first_line_indent = Inches(-0.45)
    headings.append(("REF", "References", refs_h))

    # ---- annexure
    ax = end; ann_i = P.index(ax)
    for q in P[ann_i + 1:]: remove(q._p)
    headings.append(("ANX", "Annexures", ax))
    runs_text(ax, "ANNEXURES")
    ax.runs[0].font.bold = True
    code = Path("scripts/demo.py").read_text()
    add_blocks(doc, ax._p, [
        ("p", "Annexure A: Project repository. Source code, reports and the Colab notebook: https://github.com/Stillswarm/post-viral-neurological-syndromes-mri-analysis (notebooks/demo_colab.ipynb is the demonstration; scripts/train_screening_baseline.py and scripts/evaluate_threshold_calibration.py reproduce Tables 4.1 and 4.2)."),
        ("p", "Annexure B: Demonstration script (scripts/demo.py)."),
        ("code", code),
    ], [])

    # ---- remove the second (duplicate) table of contents table, fill lists
    toc_tbl = T[2]; remove(toc_tbl._tbl)
    figs = [h for h in headings if h[0] == "FIG"]; tbls = [h for h in headings if h[0] == "TBL"]
    for tbl, items in ((T[0], figs), (T[1], tbls)):
        while len(tbl.rows) - 1 < len(items): tbl._tbl.append(copy.deepcopy(tbl.rows[-1]._tr))
        while len(tbl.rows) - 1 > len(items): remove(tbl.rows[-1]._tr)
        for row, it in zip(tbl.rows[1:], items):
            vals = [it[1].split()[-1], it[3], pages.get(it[1], "")]
            for c, v in zip(row.cells, vals): set_cell(c, v, 11, False, AL.CENTER if c is not row.cells[1] else AL.LEFT)

    # ---- table of contents
    toc_start = P.index(toc_h)
    first_fig_h = [p for p in P if p.text.strip() == "LIST OF FIGURES"][0]
    for q in P[toc_start + 1:P.index(first_fig_h)]: remove(q._p)
    toc_h.paragraph_format.space_after = Pt(10)
    page_break_before(first_fig_h); page_break_before([p for p in P if p.text.strip() == "LIST OF TABLES"][0])
    cur = toc_h._p
    entries = [("Abstract", "ABSTRACT", 0, True), ("Acknowledgement", "ACKNOWLEDGEMENT", 0, True),
               ("List of Figures", "LIST OF FIGURES", 0, True), ("List of Tables", "LIST OF TABLES", 0, True)]
    for label, key, lvl, b in entries:
        cur = tab_line(doc, cur, label, pages.get(key, ""), 0, True)
    for h in headings:
        if h[0].startswith("C") and h[0][1:].isdigit():
            cur = tab_line(doc, cur, f"CHAPTER {h[0][1:]}: {h[1]}", pages.get(h[1], ""), 0, True)
        elif h[0] in ("FIG", "TBL"): continue
        elif h[0] == "REF": cur = tab_line(doc, cur, "References", pages.get("References", ""), 0, True)
        elif h[0] == "ANX": cur = tab_line(doc, cur, "Annexures", pages.get("Annexures", ""), 0, True)
        else:
            cur = tab_line(doc, cur, f"{h[0]}   {h[1]}", pages.get(h[0] + " " + h[1], ""), 0.35 if h[0].count(".") == 1 else 0.7)

    for key in ("LIST OF FIGURES", "LIST OF TABLES", "ABSTRACT", "ACKNOWLEDGEMENT"):
        pass
    add_footer_page_number(doc)
    Path(OUT).parent.mkdir(exist_ok=True)
    doc.save(OUT)
    return headings

def page_map(headings):
    tmp = tempfile.mkdtemp()
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", tmp, OUT], capture_output=True, check=True)
    pdf = Path(tmp) / (Path(OUT).stem + ".pdf")
    txt = subprocess.run(["pdftotext", "-layout", str(pdf), "-"], capture_output=True, text=True).stdout.split("\f")
    toc_pages = {i for i, t in enumerate(txt) if "TABLE OF CONTENTS" in t}
    skip = max(toc_pages) if toc_pages else 0
    def find(s, after=0):
        for i, t in enumerate(txt):
            if i > after and re.search(r"^\s*" + re.escape(s) + r"\s*$", t, re.M): return str(i + 1)
        return ""
    pages = {"ABSTRACT": find("ABSTRACT", 0), "ACKNOWLEDGEMENT": find("ACKNOWLEDGEMENT", 0)}
    pages["LIST OF FIGURES"] = find("LIST OF FIGURES", skip); pages["LIST OF TABLES"] = find("LIST OF TABLES", skip)
    # list of tables sits after list of figures, so search after that page
    for h in headings:
        k = h[0]
        if k.startswith("C") and k[1:].isdigit(): pages[h[1]] = find(h[1], skip + 1)
        elif k in ("REF", "ANX"): pages[h[1]] = find(h[1].upper(), skip + 1)
        elif k in ("FIG", "TBL"):
            cap = f"{h[1]}: "; pages[h[1]] = next((str(i + 1) for i, t in enumerate(txt) if i > skip + 1 and cap in t), "")
        else:
            pages[k + " " + h[1]] = next((str(i + 1) for i, t in enumerate(txt) if i > skip and re.search(r"^\s*" + re.escape(k) + r"\s+" + re.escape(h[1]) + r"\s*$", t, re.M)), "")
    return pages

if __name__ == "__main__":
    hs = build({})
    pg = page_map(hs)
    build(pg)
    pg2 = page_map(hs) if False else pg
    print("built", OUT, "| pages known:", sum(1 for v in pg.values() if v), "/", len(pg))
