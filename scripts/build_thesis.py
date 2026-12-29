#!/usr/bin/env python3
"""Fill the IIIT Ranchi B.Tech thesis template with the upgraded Two-Stage project report."""
import copy, re, shutil, subprocess, tempfile
from pathlib import Path
import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH as AL, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, Inches
import report_content as C

TEMPLATE = "templates/BTech_Thesis_Format.docx"
OUT = "report/BTech_Minor_Project_Report.docx"
FIG = Path("presentation/figures")
TITLE = C.TITLE


def content():
    """Return {chapter: [blocks]}. Blocks: h, p, b, eq, fig, tbl, code."""
    F = lambda n: str(FIG / n)
    ch = {}
    ch[1] = [
        ("h", "1.1", "Motivation"),
        ("p", "Many patients who recover from SARS-CoV-2 and other viral infections experience persistent memory lapses, slowed processing, hyposmia and fatigue for months—a clinical cluster termed Post-COVID Condition (PCC) or post-viral neurological syndrome [8], [9]. Self-reported cognitive complaints often diverge from objective deficit, while full neuropsychological batteries and clinician-administered screens such as the Montreal Cognitive Assessment (MoCA) [10] require clinical time and are subject to day-of-test effort."),
        ("p", "Brain magnetic resonance imaging (MRI)—specifically Diffusion Microstructure Imaging (DMI) [11] and FreeSurfer cortical morphometry—captures objective microstructural and regional cortical alterations [1], [3], [4]. This project investigates a rigorous, leakage-safe two-stage machine-learning framework on public neuroimaging data: (Stage 1) identifying Post-COVID Neurological Syndrome among convalescent individuals, and (Stage 2) screening for objective cognitive impairment (MoCA < 26) via a systematic ablation from global MRI measures to literature-prespecified limbic/DMN regions and multimodal clinical markers."),
        ("h", "1.2", "Objectives of the Project"),
        ("b", "Survey recent neuroimaging and machine-learning literature on post-viral neurological syndromes and cognitive impairment."),
        ("b", "Conduct a privacy-preserving audit of the Hosp et al. public post-COVID MRI workbook [15] and resolve data-encoding artifacts."),
        ("b", "Develop and evaluate a Stage 1 syndrome-identification model (PCC vs Unimpaired Post-COVID, n = 127) using objective brain MRI and non-circular clinical/olfactory markers."),
        ("b", "Conduct a leakage-safe Stage 2 cognitive-screening ablation (MoCA < 26, n = 88 to n = 126) integrating 24 literature-prespecified limbic/DMN cortical regions and nested operating-threshold analysis."),
        ("b", "Deliver a reproducible Google Colab demonstration and transparently document cross-sectional limitations and longitudinal requirements."),
        ("h", "1.3", "Organisation of the Report"),
        ("p", "Chapter 2 surveys related work. Chapter 3 details the dataset audit, data-hygiene corrections, prespecified MRI features, regularised two-stage formulation and nested evaluation protocol. Chapter 4 presents the 50-fold cross-validation ablation, operating-threshold trade-offs, learned neuroanatomical weights and Colab demonstration. Chapter 5 concludes and outlines longitudinal future work."),
    ]
    ch[2] = [
        ("h", "2.1", "Post-Viral Neurological Syndromes and Cognition"),
        ("p", "Post-acute COVID-19 syndrome affects multiple organ systems, with cognitive dysfunction, fatigue and olfactory loss ranking among the most disabling sequelae [8], [9]. Proposed mechanisms include neuroinflammation, microvascular / blood–brain-barrier disruption [5] and olfactory-limbic trans-synaptic vulnerability [3], yet clinically validated imaging biomarkers remain an open research priority."),
        ("h", "2.2", "Group-Level and Regional MRI Findings"),
        ("p", "Douaud et al. analysed longitudinal pre-/post-infection brain scans in 785 UK Biobank participants and identified significant grey-matter thickness loss in orbitofrontal, parahippocampal and limbic regions alongside accelerated cognitive decline [3]. Hosp et al. applied Diffusion Microstructure Imaging (DMI) across post-COVID patients (89 PCC, 38 unimpaired post-COVID controls and 46 healthy controls), linking microstructural free-water shifts to cognitive impairment, olfactory dysfunction and fatigue [4]. Seo et al. further tied post-COVID cognitive impairment in 269 infected participants to frontoparietal and default-mode network (DMN) cortical alterations [1]."),
        ("h", "2.3", "Machine Learning Approaches"),
        ("p", "Rau et al. classified PCC diagnosis across 127 infected individuals using diffusion MRI features [2], while Walders et al. modelled 3-year post-COVID trajectories from clinical and fluid markers [7]. For small-sample clinical neuroimaging (n ≈ 100–130), L2-regularised logistic regression [12]–[14] with literature-prespecified anatomical regions provides calibrated, interpretable weights while preventing the severe overfitting caused by unconstrained feature search over hundreds of morphometric variables."),
        ("tbl", "Table 2.1", "Summary of related work", ["Ref.", "Study", "Data / method", "Main finding", "Relevance / Limitation"],
            [[f"[{r[0]}]", r[1], r[2], r[3], r[4]] for r in C.LIT], [0.45, 1.1, 1.8, 1.9, 1.6]),
        ("h", "2.4", "Research Gap"),
        ("p", "Prior studies demonstrate strong group-level brain alterations, yet individual-level cognitive screening from compact whole-brain averages performs near chance, and small-sample models risk inflation from data leakage or circular symptom predictors. This project bridges that gap through a transparent two-stage pipeline with strict fold-level isolation and neuroanatomically prespecified regional features."),
    ]
    ch[3] = [
        ("h", "3.1", "Two-Stage Problem Formulation"),
        ("p", "Given extracted brain MRI features and non-circular clinical markers x for a SARS-CoV-2 convalescent patient, we define two linked tasks: (Stage 1) estimate P(group = PCC | x) among post-COVID individuals (n = 127: 89 PCC vs 38 Unimpaired Post-COVID [UPC]), and (Stage 2) estimate P(MoCA < 26 | x) across MoCA-labeled post-COVID individuals (n = 126: 43 impaired vs 83 unimpaired)."),
        ("h", "3.2", "Methodology and Pipeline Design"),
        ("p", "Figure 3.1 illustrates the end-to-end architecture: workbook verification and age-bin cleaning, cohort construction, extraction of 30 prespecified MRI features (6 DMI + 24 limbic/DMN ROIs) plus non-circular clinical markers, fold-isolated imputation and z-score scaling, and class-balanced L2 logistic regression."),
        ("fig", "Figure 3.1", "Two-stage leakage-safe post-COVID MRI diagnosis and cognitive-screening pipeline", F("pipeline.png"), 6.4),
        ("h", "3.2.1", "Dataset Audit and Age-Encoding Correction"),
        ("p", "The Hosp et al. workbook [15] (Dryad doi:10.5061/dryad.kkwh70s9g, verified SHA-256 d5488983…24b9af) contains 173 records across four sheets (701 combined fields): 89 PCC, 38 UPC and 46 healthy non-COVID controls (HNC). HNC participants have no MoCA scores; among post-COVID participants, 88/89 PCC and 38/38 UPC have MoCA scores (n = 126; 43 with MoCA < 26)."),
        ("p", "Our schema audit uncovered two critical issues in naive baseline modelling: (1) an Excel drag-fill artifact in the 5-year age bin '30-34' produced 25 spurious strings ('30-35' through '30-58', yielding 37 unique age strings), causing raw one-hot demographic models to overfit below chance (ROC-AUC 0.495); parsing bins to numeric midpoints resolves this bug; and (2) restricting cognitive screening to PCC-only (n = 88) discarded all 38 UPC patients, inducing spectrum/range-restriction bias."),
        ("h", "3.2.2", "Prespecified Feature Groups and Leakage Controls"),
        ("p", "Rather than searching across all 675 FreeSurfer variables on n = 126, we prespecified 24 regional morphometric features directly from Douaud et al. [3] and Seo et al. [1] alongside the 6 whole-brain DMI fractions (Table 3.1). To eliminate circularity, Stage 1 excludes subjective PCC-defining flags (attention, memory, fatigue, disability), and Stage 2 excludes MoCA and subjective cognitive complaints."),
        ("tbl", "Table 3.1", "Prespecified MRI and non-circular clinical feature groups", ["Feature group", "Neurobiological / clinical description", "Used in"],
            [[f[0], f[1], f[2]] for f in C.FEATURES], [1.9, 3.6, 1.1]),
        ("h", "3.2.3", "Regularised Classifier and Nested Validation"),
        ("p", "Within each training fold, missing clinical values are median-imputed and features are z-scored, x̃ⱼ = (xⱼ − μⱼ)/σⱼ. Class-balanced L2 logistic regression estimates:"),
        ("eq", "P(y = 1 | x) = σ(wᵀx̃ + b),     min −Σᵢ ω_{yᵢ} [ yᵢ log pᵢ + (1 − yᵢ) log(1 − pᵢ) ] + (1 / 2C) ‖w‖²"),
        ("p", "Strong ridge shrinkage (C = 0.04, λ = 25) prevents overfitting for 30–36 predictors. Evaluation uses 5-fold stratified CV repeated 10 times (50 folds, seed 2026). For high-sensitivity triage, nested 4-fold inner CV selects the highest threshold achieving ≥ 0.80 sensitivity strictly on each outer training set."),
    ]
    ch[4] = [
        ("h", "4.1", "Two-Stage and Ablation Results"),
        ("p", "Table 4.1 and Figure 4.1 summarise 50-fold cross-validated performance across both stages. In Stage 1 (PCC vs UPC, n = 127), the six whole-brain DMI measures alone achieve a ROC-AUC of 0.738 ± 0.086 (balanced accuracy 0.673), rising to 0.818 ± 0.060 (balanced accuracy 0.719, Brier 0.178 vs 0.210 majority reference) when combined with cleaned age, sex, acute severity and objective Sniffin' Sticks olfaction."),
        ("p", "In Stage 2 (MoCA < 26 screening), resolving spectrum restriction (n = 88 → 126) lifts 6-DMI ROC-AUC from 0.554 ± 0.120 to 0.615 ± 0.108. Adding the 24 literature-prespecified limbic/DMN cortical regions raises pure MRI performance to 0.659 ± 0.091 (balanced accuracy 0.601), and integrating 6 non-cognitive clinical markers reaches 0.722 ± 0.074 (balanced accuracy 0.648, sensitivity 0.593, specificity 0.703, Brier 0.212 vs 0.225 majority baseline) while halving fold variability."),
        ("tbl", "Table 4.1", "50-fold cross-validated performance (5-fold × 10 repeats, mean ± SD)", ["Stage & Model", "ROC-AUC", "Balanced acc.", "Sensitivity", "Specificity", "Brier"],
            [list(r) for r in C.RESULTS], [1.95, 0.95, 0.9, 0.9, 0.9, 0.9]),
        ("fig", "Figure 4.1", "Stage 2 cognitive-screening ablation and Stage 1 syndrome diagnosis ROC-AUC (50 folds)", F("model_comparison.png"), 5.6),
        ("h", "4.2", "Nested Threshold Selection and Operating Trade-Off"),
        ("p", "In the initial naive 6-DMI pilot (ROC-AUC 0.554), forcing ≥ 0.80 sensitivity collapsed outer-fold specificity to 0.137 ± 0.130 (balanced accuracy 0.477). In the upgraded 36-feature multimodal model (ROC-AUC 0.722), nested CV selects a mean threshold of 0.395 ± 0.032, achieving 0.821 ± 0.146 sensitivity while more than tripling specificity to 0.472 ± 0.141 (balanced accuracy 0.646; Table 4.2, Figure 4.2)."),
        ("tbl", "Table 4.2", "Nested 0.80-sensitivity operating point: initial pilot vs upgraded multimodal model", ["Measure", "Naive 6-DMI (n=88)", "Multimodal (t=0.50)", "Multimodal (Nested ≥0.80)"],
            [["Selected threshold", "0.275 ± 0.037", "0.500 (fixed)", "0.395 ± 0.032"],
             ["Outer-fold ROC-AUC", "0.554 ± 0.120", "0.722 ± 0.074", "0.722 ± 0.074"],
             ["Outer-fold sensitivity", "0.816 ± 0.166", "0.593 ± 0.161", "0.821 ± 0.146"],
             ["Outer-fold specificity", "0.137 ± 0.130", "0.703 ± 0.101", "0.472 ± 0.141"],
             ["Outer-fold balanced acc.", "0.477 ± 0.080", "0.648 ± 0.088", "0.646 ± 0.067"],
             ["Out-of-fold Brier score", "0.249 ± 0.008", "0.212 ± 0.005", "0.212 ± 0.005"]], [2.2, 1.4, 1.4, 1.6]),
        ("fig", "Figure 4.2", "Sensitivity, specificity and balanced accuracy across screening operating points", F("threshold_tradeoff.png"), 4.8),
        ("h", "4.3", "Sample Predictions and Neurobiological Interpretation"),
        ("p", "Table 4.3 shows two-stage predictions from scripts/demo.py across three representative profiles (cohort median, resilient −0.30 SD risk, and vulnerable +0.30 SD risk). Table 4.4 lists the strongest standardised weights: Stage 1 is driven by lower Sniffin' Sticks olfaction (−0.685), elevated white-matter free-water (+0.541) and reduced grey-matter extra-neurite fraction (−0.363), replicating Hosp et al. [4]; Stage 2 cognitive risk is driven by acute olfactory pathway involvement (+0.297), mood burden (+0.249), and cortical thinning in bilateral Precuneus (−0.191, −0.139), Superior Parietal (−0.190) and Isthmus Cingulate (−0.177)—key hubs of the default-mode and attention networks [1], [3]."),
        ("tbl", "Table 4.3", "Two-stage sample predictions (scripts/demo.py & Google Colab)", ["Patient Profile", "Stage 1 PCC Prob.", "Stage 2 MoCA<26 Risk", "Cognitive Flag"],
            [list(r) for r in C.SAMPLES], [2.4, 1.3, 1.4, 1.4]),
        ("tbl", "Table 4.4", "Top learned standardised coefficients across Stage 1 and Stage 2", ["Biomarker / Brain Region", "Standardised Weight & Direction"],
            [list(w) for w in C.TOP_WEIGHTS], [3.8, 2.4]),
        ("h", "4.4", "Limitations"),
        ("b", "Single-centre, cross-sectional cohort (n = 127 post-COVID); cannot forecast future longitudinal decline without follow-up visits."),
        ("b", "No explicit participant ID column in the public workbook (one scan per participant per source study)."),
        ("b", "Class-balanced weighting shifts raw probabilities upward; external Platt/isotonic recalibration is required before clinical triage."),
    ]
    ch[5] = [
        ("h", "5.1", "Conclusion of Work"),
        ("p", "This project delivered an audited, leakage-safe Two-Stage Brain MRI workflow for post-viral neurological syndromes. By resolving an Excel age-encoding artifact in the public Dryad workbook, expanding from a range-restricted PCC-only subset (n = 88) to the full post-COVID cohort (n = 127 / 126), and integrating 24 literature-prespecified limbic and DMN FreeSurfer regions alongside whole-brain DMI microstructure, Stage 1 syndrome diagnosis reached 0.738 ROC-AUC from pure MRI (0.818 multimodal), while Stage 2 MoCA < 26 cognitive screening improved from 0.554 to 0.659 (MRI-only) and 0.722 (multimodal), more than tripling specificity at an 82%-sensitivity screening threshold."),
        ("h", "5.2", "Future Scope"),
        ("b", "Evaluate longitudinal cognitive prognosis on paired baseline-MRI and follow-up-cognition cohorts (Geneva COVID-COG and UK Biobank COVID re-imaging)."),
        ("b", "Explore parcel-level DMI microstructure and calibrated non-linear ensembles with SHAP explanations on multi-centre cohorts."),
        ("b", "Perform external clinical validation and probability recalibration in partnership with neurologists."),
    ]
    return ch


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
    f.alignment = align
    f.space_before = Pt(before)
    f.space_after = Pt(after)
    f.line_spacing = line
    if indent is not None:
        f.left_indent = Inches(indent)
    if keep:
        f.keep_with_next = True
    for r in p.runs:
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.italic = italic


def set_cell(cell, text, size=10, bold=False, align=AL.LEFT):
    cell.text = ""
    p = cell.paragraphs[0]
    r = p.add_run(text)
    r.font.size = Pt(size)
    r.font.bold = bold
    p.alignment = align
    p.paragraph_format.space_after = Pt(0)


def shade(cell, color):
    tcPr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear")
    sh.set(qn("w:color"), "auto")
    sh.set(qn("w:fill"), color)
    tcPr.append(sh)


def borders(tbl):
    tblPr = tbl._tbl.tblPr
    b = OxmlElement("w:tblBorders")
    for k in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{k}")
        e.set(qn("w:val"), "single")
        e.set(qn("w:sz"), "4")
        e.set(qn("w:color"), "808080")
        b.append(e)
    tblPr.append(b)


def add_blocks(doc, anchor, blocks, headings):
    cur = anchor
    for blk in blocks:
        kind = blk[0]
        if kind == "h":
            p, cur = para_after(cur, doc)
            p.add_run(f"{blk[1]}  {blk[2]}")
            top = blk[1].count(".") == 1
            fmt(p, 13 if top else 12, bold=True, italic=not top, align=AL.LEFT, before=10, after=4, keep=True)
            headings.append((blk[1], blk[2], p))
        elif kind == "p":
            p, cur = para_after(cur, doc)
            p.add_run(blk[1])
            fmt(p)
        elif kind == "b":
            p, cur = para_after(cur, doc)
            p.add_run("•\t" + blk[1])
            fmt(p, after=3)
            p.paragraph_format.left_indent = Inches(0.4)
            p.paragraph_format.first_line_indent = Inches(-0.25)
        elif kind == "eq":
            p, cur = para_after(cur, doc)
            p.add_run(blk[1])
            fmt(p, 12, italic=True, align=AL.CENTER, before=4, after=6)
        elif kind == "code":
            for line in blk[1].splitlines():
                p, cur = para_after(cur, doc)
                r = p.add_run(line if line else " ")
                r.font.name = "Courier New"
                fmt(p, 8.5, align=AL.LEFT, after=0, line=1.0)
                r.font.name = "Courier New"
        elif kind == "fig":
            p, cur = para_after(cur, doc)
            p.add_run().add_picture(blk[3], width=Inches(blk[4]))
            p.alignment = AL.CENTER
            p.paragraph_format.keep_with_next = True
            p.paragraph_format.space_before = Pt(6)
            c, cur = para_after(cur, doc)
            c.add_run(f"{blk[1]}: {blk[2]}")
            fmt(c, 11, bold=True, align=AL.CENTER, after=10)
            headings.append(("FIG", f"{blk[1]}", c, blk[2]))
        elif kind == "tbl":
            _, no, cap, hdr, rows, widths = blk
            c, cur = para_after(cur, doc)
            c.add_run(f"{no}: {cap}")
            fmt(c, 11, bold=True, align=AL.CENTER, before=8, after=4, keep=True)
            headings.append(("TBL", no, c, cap))
            t = doc.add_table(rows=1 + len(rows), cols=len(hdr))
            borders(t)
            for j, h in enumerate(hdr):
                set_cell(t.cell(0, j), h, 10, True, AL.CENTER)
                shade(t.cell(0, j), "D9E2F3")
            for i, row in enumerate(rows, 1):
                for j, v in enumerate(row):
                    set_cell(t.cell(i, j), v, 9.5 if len(hdr) > 3 else 10.5)
            t.autofit = False
            k = 6.8 / sum(widths)
            for row in t.rows:
                for j, w in enumerate(widths):
                    row.cells[j].width = Inches(w * k)
            for j, w in enumerate(widths):
                t.columns[j].width = Inches(w * k)
            for row in t.rows[:-1]:
                for cell in row.cells:
                    for q in cell.paragraphs:
                        q.paragraph_format.keep_with_next = True
            cur.addnext(t._tbl)
            cur = t._tbl
            sp, cur = para_after(cur, doc)
            fmt(sp, 6, after=4)
    return cur


def tab_line(doc, anchor, text, page, indent=0.0, bold=False):
    p, el = para_after(anchor, doc)
    p.add_run(f"{text}\t{page}" if page else text)
    fmt(p, 12, bold=bold, align=AL.LEFT, after=2, line=1.15, indent=indent)
    if page:
        width = doc.sections[0].page_width - doc.sections[0].left_margin - doc.sections[0].right_margin
        p.paragraph_format.tab_stops.add_tab_stop(width, WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
    return el


def page_break_before(p):
    p.paragraph_format.page_break_before = True


def add_footer_page_number(doc):
    f = doc.sections[0].footer
    p = f.paragraphs[0]
    p.alignment = AL.CENTER
    for typ, txt in (("begin", None), (None, " PAGE "), ("end", None)):
        r = p.add_run()
        if typ:
            e = OxmlElement("w:fldChar")
            e.set(qn("w:fldCharType"), typ)
        else:
            e = OxmlElement("w:instrText")
            e.set(qn("xml:space"), "preserve")
            e.text = txt
        r._r.append(e)


def build(pages):
    doc = docx.Document(TEMPLATE)
    P = list(doc.paragraphs)
    T = list(doc.tables)

    def find(prefix, start=0, last=False):
        hits = [P[i] for i in range(start, len(P)) if P[i].text.strip().startswith(prefix)]
        if not hits:
            raise KeyError(prefix)
        return hits[-1] if last else hits[0]

    runs_text(P[0], TITLE)
    fmt(P[0], 16, bold=True, italic=False, align=AL.CENTER, after=10)
    runs_text(find("(Department of"), f"({C.DEPARTMENT})")
    runs_text(find("(Embedded Systems"), f"({C.SPECIALIZATION})")
    pn, pr = find("(Name of Student)"), find("(Registration No.)")
    (n1, e1), (n2, e2) = C.STUDENTS
    n2p, r2p = copy.deepcopy(pn._p), copy.deepcopy(pr._p)
    pr._p.addnext(n2p)
    n2p.addnext(r2p)
    runs_text(pn, n1)
    runs_text(pr, f"({e1})")
    from docx.text.paragraph import Paragraph
    runs_text(Paragraph(n2p, pn._parent), n2)
    runs_text(Paragraph(r2p, pn._parent), f"({e2})")
    runs_text(find("Name 1"), C.SUPERVISOR)
    runs_text(find("(Designation, Name of Company)"), "(Faculty Advisor, IIIT Ranchi)")
    s2 = find("Name 2")
    for el in (s2._p, find("(Designation, Department)")._p):
        remove(el)

    blanks = [q for q in P[:36] if not q.text.strip() and not q._p.xpath(".//w:drawing") and not q._p.xpath(".//w:pict")]
    for q in blanks[-4:-1]:
        remove(q._p)

    runs_text(find("Name:"), "Name: " + " and ".join(n for n, _ in C.STUDENTS))
    runs_text(find("Roll No.:"), "Roll No.: " + ", ".join(e for _, e in C.STUDENTS))

    page_break_before(find("CANDIDATE DECLARATION"))
    page_break_before(find("CERTIFICATE"))
    cert = find("This is to certify")
    for r in cert.runs:
        t = r.text
        if t == "Thesis Title":
            r.text = TITLE
        elif t == "Name of Candidate":
            r.text = " and ".join(f"{n} ({e})" for n, e in C.STUDENTS)
        elif t.startswith("is an authentic record"):
            r.text = "is an authentic record of the research work done by them "
        elif t == "/her ":
            r.text = ""
        elif t == "xxxxxxx ":
            r.text = "__________ "
        elif t == "xxxxxxx":
            r.text = "__________"
        elif t == "Name of Supervisor":
            r.text = C.SUPERVISOR

    abs_h = find("ABSTRACT")
    ack_h = find("ACKNOWLEDGEMENT")
    toc_h = find("TABLE OF CONTENTS")
    for el in [p._p for p in P[P.index(abs_h) + 1:P.index(ack_h)]]:
        remove(el)
    abstract = [
        "Persistent cognitive and neurological complaints following viral infections such as SARS-CoV-2 are common yet difficult to quantify objectively. This project develops and evaluates a leakage-safe, two-stage brain MRI machine-learning workflow using the public Hosp et al. post-COVID cohort (127 SARS-CoV-2 convalescent participants: 89 Post-COVID Condition [PCC] and 38 Unimpaired Post-COVID [UPC]; 126 with Montreal Cognitive Assessment [MoCA] scores).",
        "First, a schema and data-hygiene audit uncovered an Excel drag-fill artifact in the workbook's 5-year age bins that previously degraded demographic models below chance, as well as spectrum-restriction bias when excluding UPC controls. Second, using 5-fold stratified cross-validation repeated 10 times (50 folds) with fold-isolated preprocessing and class-balanced L2 logistic regression, we evaluated Stage 1 syndrome diagnosis (PCC vs UPC) and Stage 2 cognitive-impairment screening (MoCA < 26).",
        "In Stage 1, six whole-brain Diffusion Microstructure Imaging (DMI) features alone achieved a ROC-AUC of 0.738 ± 0.086, rising to 0.818 ± 0.060 when paired with demographics, acute severity and objective Sniffin' Sticks olfaction. In Stage 2, cognitive-screening ROC-AUC improved systematically from 0.554 ± 0.120 (initial PCC-only global DMI baseline, n = 88) to 0.659 ± 0.091 using MRI alone after incorporating 24 literature-prespecified limbic and default-mode network FreeSurfer ROIs, and reached 0.722 ± 0.074 in the multimodal MRI + non-cognitive clinical model—more than tripling outer-fold specificity (0.137 to 0.472) at a nested 80%-sensitivity operating point. An interactive Google Colab notebook reproduces training and two-stage risk scoring.",
        "Keywords: post-COVID condition, brain MRI, diffusion microstructure imaging, FreeSurfer morphometry, cognitive screening, MoCA, logistic regression.",
    ]
    cur = abs_h._p
    for t in abstract:
        p, cur = para_after(cur, doc)
        p.add_run(t)
        fmt(p, 12, after=8)
    page_break_before(ack_h)

    for el in [p._p for p in P[P.index(ack_h) + 1:P.index(toc_h) - 1]]:
        remove(el)
    cur = ack_h._p
    for t in [
        "We express our sincere gratitude to our faculty advisor, " + C.SUPERVISOR + ", for his guidance, encouragement and valuable feedback throughout this project.",
        "We thank the Indian Institute of Information Technology Ranchi for providing the academic environment and facilities for this work, and Hosp et al. for making their post-COVID neuroimaging dataset publicly available.",
        "Finally, we thank our families and friends for their constant support.",
    ]:
        p, cur = para_after(cur, doc)
        p.add_run(t)
        fmt(p, 12, after=8, line=1.5)

    heads = [p for p in P if p.style.name == "Header" and p.text.strip().startswith("CHAPTER")]
    refs_h = [p for p in P if p.text.strip() == "REFERENCES"][-1]
    titles = {
        1: "INTRODUCTION",
        2: "LITERATURE SURVEY",
        3: "DESIGN AND METHODOLOGY",
        4: "SIMULATION RESULTS AND DISCUSSION",
        5: "CONCLUSION AND FUTURE SCOPE",
    }
    ch = content()
    headings = []
    for n, h in enumerate(heads, 1):
        idx = P.index(h)
        nxt = P.index(heads[n]) if n < len(heads) else P.index(refs_h)
        title_p = None
        for q in P[idx + 1:nxt]:
            if q.text.strip() and title_p is None:
                title_p = q
                continue
            if title_p is not None or not q.text.strip():
                remove(q._p)
        runs_text(h, f"CHAPTER {n}")
        runs_text(title_p, titles[n])
        page_break_before(h)
        h.paragraph_format.space_after = Pt(6)
        for r in h.runs + title_p.runs:
            r.font.bold = True
        title_p.paragraph_format.space_after = Pt(10)
        headings.append((f"C{n}", titles[n], h))
        add_blocks(doc, title_p._p, ch[n], headings)

    page_break_before(refs_h)
    ref_i = P.index(refs_h)
    end = [p for p in P if p.text.strip().startswith("ANNEXURES")][0]
    for q in P[ref_i + 1:P.index(end)]:
        remove(q._p)
    cur = refs_h._p
    groups = [
        ("Journal / Conference Papers", range(1, 13)),
        ("Reference / Hand Books", range(13, 15)),
        ("Web / Datasets", range(15, 16)),
    ]
    for g, rng in groups:
        p, cur = para_after(cur, doc)
        p.add_run(g)
        fmt(p, 12, italic=True, bold=True, align=AL.LEFT, before=8, after=4)
        for i in rng:
            p, cur = para_after(cur, doc)
            p.add_run(f"[{i}] {C.REFS[i - 1]}")
            fmt(p, 11, after=4, line=1.15)
            p.paragraph_format.left_indent = Inches(0.45)
            p.paragraph_format.first_line_indent = Inches(-0.45)
    headings.append(("REF", "References", refs_h))

    ax = end
    ann_i = P.index(ax)
    for q in P[ann_i + 1:]:
        remove(q._p)
    headings.append(("ANX", "Annexures", ax))
    runs_text(ax, "ANNEXURES")
    ax.runs[0].font.bold = True
    code = Path("scripts/demo.py").read_text(encoding="utf-8")
    add_blocks(doc, ax._p, [
        ("p", "Annexure A: Project repository — https://github.com/Stillswarm/post-viral-neurological-syndromes-mri-analysis (notebooks/demo_colab.ipynb runs the interactive two-stage demo; scripts/train_screening_baseline.py and scripts/evaluate_threshold_calibration.py reproduce Tables 4.1 and 4.2)."),
        ("p", "Annexure B: Two-stage demonstration script (scripts/demo.py)."),
        ("code", code),
    ], [])

    toc_tbl = T[2]
    remove(toc_tbl._tbl)
    figs = [h for h in headings if h[0] == "FIG"]
    tbls = [h for h in headings if h[0] == "TBL"]
    for tbl, items in ((T[0], figs), (T[1], tbls)):
        while len(tbl.rows) - 1 < len(items):
            tbl._tbl.append(copy.deepcopy(tbl.rows[-1]._tr))
        while len(tbl.rows) - 1 > len(items):
            remove(tbl.rows[-1]._tr)
        for row, it in zip(tbl.rows[1:], items):
            vals = [it[1].split()[-1], it[3], pages.get(it[1], "")]
            for c, v in zip(row.cells, vals):
                set_cell(c, v, 11, False, AL.CENTER if c is not row.cells[1] else AL.LEFT)

    toc_start = P.index(toc_h)
    first_fig_h = [p for p in P if p.text.strip() == "LIST OF FIGURES"][0]
    for q in P[toc_start + 1:P.index(first_fig_h)]:
        remove(q._p)
    toc_h.paragraph_format.space_after = Pt(10)
    page_break_before(first_fig_h)
    page_break_before([p for p in P if p.text.strip() == "LIST OF TABLES"][0])
    cur = toc_h._p
    entries = [
        ("Abstract", "ABSTRACT", 0, True),
        ("Acknowledgement", "ACKNOWLEDGEMENT", 0, True),
        ("List of Figures", "LIST OF FIGURES", 0, True),
        ("List of Tables", "LIST OF TABLES", 0, True),
    ]
    for label, key, lvl, b in entries:
        cur = tab_line(doc, cur, label, pages.get(key, ""), 0, True)
    for h in headings:
        if h[0].startswith("C") and h[0][1:].isdigit():
            cur = tab_line(doc, cur, f"CHAPTER {h[0][1:]}: {h[1]}", pages.get(h[1], ""), 0, True)
        elif h[0] in ("FIG", "TBL"):
            continue
        elif h[0] == "REF":
            cur = tab_line(doc, cur, "References", pages.get("References", ""), 0, True)
        elif h[0] == "ANX":
            cur = tab_line(doc, cur, "Annexures", pages.get("Annexures", ""), 0, True)
        else:
            cur = tab_line(doc, cur, f"{h[0]}   {h[1]}", pages.get(h[0] + " " + h[1], ""), 0.35 if h[0].count(".") == 1 else 0.7)

    add_footer_page_number(doc)
    Path(OUT).parent.mkdir(exist_ok=True)
    doc.save(OUT)
    return headings


def page_map(headings):
    soffice = shutil.which("soffice")
    pdftotext = shutil.which("pdftotext")
    if not soffice or not pdftotext:
        return {}
    tmp = tempfile.mkdtemp()
    subprocess.run([soffice, "--headless", "--convert-to", "pdf", "--outdir", tmp, OUT], capture_output=True, check=True)
    pdf = Path(tmp) / (Path(OUT).stem + ".pdf")
    txt = subprocess.run([pdftotext, "-layout", str(pdf), "-"], capture_output=True, text=True).stdout.split("\f")
    toc_pages = {i for i, t in enumerate(txt) if "TABLE OF CONTENTS" in t}
    skip = max(toc_pages) if toc_pages else 0

    def find(s, after=0):
        for i, t in enumerate(txt):
            if i > after and re.search(r"^\s*" + re.escape(s) + r"\s*$", t, re.M):
                return str(i + 1)
        return ""

    pages = {"ABSTRACT": find("ABSTRACT", 0), "ACKNOWLEDGEMENT": find("ACKNOWLEDGEMENT", 0)}
    pages["LIST OF FIGURES"] = find("LIST OF FIGURES", skip)
    pages["LIST OF TABLES"] = find("LIST OF TABLES", skip)
    for h in headings:
        k = h[0]
        if k.startswith("C") and k[1:].isdigit():
            pages[h[1]] = find(h[1], skip + 1)
        elif k in ("REF", "ANX"):
            pages[h[1]] = find(h[1].upper(), skip + 1)
        elif k in ("FIG", "TBL"):
            cap = f"{h[1]}: "
            pages[h[1]] = next((str(i + 1) for i, t in enumerate(txt) if i > skip + 1 and cap in t), "")
        else:
            pages[k + " " + h[1]] = next((str(i + 1) for i, t in enumerate(txt) if i > skip and re.search(r"^\s*" + re.escape(k) + r"\s+" + re.escape(h[1]) + r"\s*$", t, re.M)), "")
    return pages


if __name__ == "__main__":
    hs = build({})
    pg = page_map(hs)
    if pg:
        build(pg)
    print("built", OUT, "| pages mapped:", sum(1 for v in pg.values() if v), "/", len(pg))
