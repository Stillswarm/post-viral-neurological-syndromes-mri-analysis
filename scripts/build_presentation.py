#!/usr/bin/env python3
"""Fill the IIIT Ranchi PPT template with the upgraded Two-Stage & Ablation project content."""
import copy
from pathlib import Path
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Emu, Pt
import report_content as C

TEMPLATE = "templates/PPT_Template_IIIT_Ranchi.pptx"
OUT = "presentation/Minor_Project_Presentation.pptx"
FIG = Path("presentation/figures")
NAVY = RGBColor(0x1F, 0x38, 0x64)
L, W = 600000, 10990000        # body left / width
TOP = 1250000


def set_paras(tf, items, size):
    """items: str or (str, level). First paragraph is reused to keep template formatting."""
    tf.clear()
    first = True
    for it in items:
        text, lvl = (it, 0) if isinstance(it, str) else it
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.level = lvl
        r = p.add_run()
        r.text = text
        r.font.size = Pt(size - 2 * lvl)


def body(slide, items, size=18, box=None):
    ph = slide.placeholders[1]
    l, t, w, h = box or (L, TOP, W, 4900000)
    ph.left, ph.top, ph.width, ph.height = Emu(l), Emu(t), Emu(w), Emu(h)
    set_paras(ph.text_frame, items, size)
    ph.text_frame.word_wrap = True
    return ph


def table(slide, rows, widths, left, top, size=11, row_h=330000):
    shape = slide.shapes.add_table(len(rows), len(rows[0]), Emu(left), Emu(top), Emu(sum(widths)), Emu(row_h * len(rows)))
    tbl = shape.table
    for j, w in enumerate(widths):
        tbl.columns[j].width = Emu(w)
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            c = tbl.cell(i, j)
            c.text = str(val)
            c.margin_left = c.margin_right = Emu(50000)
            c.margin_top = c.margin_bottom = Emu(20000)
            is_highlight = (i > 0 and ("Multimodal" in str(row[0]) or "MRI + Objective" in str(row[0])))
            for p in c.text_frame.paragraphs:
                for r in p.runs:
                    r.font.size = Pt(size)
                    r.font.bold = (i == 0 or is_highlight)
                    r.font.color.rgb = RGBColor(255, 255, 255) if i == 0 else RGBColor(0, 0, 0)
            c.fill.solid()
            if i == 0:
                c.fill.fore_color.rgb = NAVY
            elif is_highlight:
                c.fill.fore_color.rgb = RGBColor(0xD6, 0xEA, 0xF8)
            else:
                c.fill.fore_color.rgb = RGBColor(0xE9, 0xEE, 0xF6) if i % 2 else RGBColor(255, 255, 255)
    return shape


def caption(slide, text, left, top, width, size=12, bold=False):
    tb = slide.shapes.add_textbox(Emu(left), Emu(top), Emu(width), Emu(450000))
    tb.text_frame.word_wrap = True
    p = tb.text_frame.paragraphs[0]
    r = p.add_run()
    r.text = text
    r.font.size = Pt(size)
    r.font.bold = bold
    return tb


def set_title(slide, text):
    runs = slide.shapes.title.text_frame.paragraphs[0].runs
    runs[0].text = text
    for r in runs[1:]:
        r.text = ""


def new_slide_after(prs, ref, title):
    s = prs.slides.add_slide(ref.slide_layout)
    s.shapes.title._element.getparent().remove(s.shapes.title._element)
    t = copy.deepcopy(ref.shapes.title._element)
    s.shapes._spTree.append(t)
    set_title(s, title)
    for sh in ref.shapes:  # copy slide-number placeholder
        if sh.is_placeholder and sh.placeholder_format.type is not None and "SLIDE_NUMBER" in str(sh.placeholder_format.type):
            s.shapes._spTree.append(copy.deepcopy(sh._element))
    lst = prs.slides._sldIdLst
    ids = list(lst)
    new = ids[-1]
    lst.remove(new)
    lst.insert(list(lst).index(ids[list(prs.slides).index(ref)]) + 1, new)
    return s


def drop(slide, shapes):
    for sh in shapes:
        sh._element.getparent().remove(sh._element)


def main():
    prs = Presentation(TEMPLATE)
    S = list(prs.slides)

    # 1 Title slide: keep template formatting, replace text paragraph by paragraph
    tb = [s for s in S[0].shapes if s.name == "Text Placeholder 2"][0]
    names = iter(f"{n} ({e})" for n, e in C.STUDENTS)
    for p in tb.text_frame.paragraphs:
        t = p.text.strip()
        new = None
        if t.startswith("Major/Minor"):
            new = "Minor Project Presentation"
        elif t.startswith("----"):
            new = C.TITLE.upper()
        elif t.startswith("Name"):
            new = next(names)
        elif t.startswith("Prof."):
            new = C.SUPERVISOR
        elif t.startswith("Dept."):
            new = C.DEPARTMENT
        if new and p.runs:
            p.runs[0].text = new
            for r in p.runs[1:]:
                r.text = ""
            if t.startswith("----"):
                p.runs[0].font.size = Pt(20)

    blanks = [p for p in tb.text_frame.paragraphs if not p.text.strip()]
    for p in blanks[-2:-1]:
        p._p.getparent().remove(p._p)

    # 3 Problem statement
    drop(S[2], [sh for sh in S[2].shapes if not sh.is_placeholder])
    body(S[2], [
        "Persistent neurological complaints (“brain fog”, fatigue, hyposmia) follow SARS-CoV-2 and other viral infections.",
        "Subjective complaints poorly match objective cognitive deficit, while full neuropsychological batteries are time-intensive.",
        "Two linked clinical questions addressed in our framework:",
        ("Stage 1 (Early Syndrome Identification): distinguish Post-COVID Condition (PCC) from Unimpaired Post-COVID (UPC) using MRI.", 1),
        ("Stage 2 (Cognitive Outcome Screening): flag objective cognitive impairment (MoCA < 26) across post-COVID patients.", 1),
        "Formulation:  p(y = 1 | x) = σ(wᵀx̃ + b)  with fold-safe scaling and balanced L2 regularisation.",
    ], 17)

    # 4 Introduction
    drop(S[3], [sh for sh in S[3].shapes if not sh.is_placeholder])
    body(S[3], [
        "Diffusion Microstructure Imaging (DMI) separates tissue water into intra-neurite, extra-neurite and CSF free-water fractions [11].",
        "FreeSurfer cortical morphometry captures focal limbic, orbitofrontal and default-mode network (DMN) thinning [1], [3].",
        "Prior studies establish group-level MRI shifts [3], [4], whereas naive whole-brain averages perform poorly for individual cognitive screening.",
        "Our contribution: data-hygiene audit (catching an Excel age-bin bug), spectrum expansion (n = 88 → 127), and a two-stage multimodal MRI + clinical pipeline validated over 50 stratified CV folds, plus a live Google Colab demo.",
    ], 17)

    # 5 Literature survey (table across two slides)
    drop(S[4], [sh for sh in S[4].shapes if sh.name == "Picture 6"])
    hdr = ("Ref", "Study", "Data / method", "Main finding", "Relevance / Limitation")
    wd = [450000, 1650000, 2900000, 3200000, 2790000]
    S[4].placeholders[1].text_frame.clear()
    S[4].placeholders[1]._element.getparent().remove(S[4].placeholders[1]._element)
    set_title(S[4], "LITERATURE SURVEY (1/2)")
    table(S[4], [hdr] + [(f"[{r[0]}]",) + r[1:] for r in C.LIT[:5]], wd, 600000, TOP, 11, 700000)
    lit2 = new_slide_after(prs, S[4], "LITERATURE SURVEY (2/2)")
    table(lit2, [hdr] + [(f"[{r[0]}]",) + r[1:] for r in C.LIT[5:]], wd, 600000, TOP, 11, 700000)
    caption(lit2, "Key takeaway: whole-brain diffusion shifts mark post-COVID syndrome [2], [4], while cognitive deficit localises "
            "to limbic, orbitofrontal and DMN parietal-cingulate cortex [1], [3]—motivating our two-stage design.", 600000, 5400000, W, 13.5, True)

    # 6 Challenges & Data-Audit Discoveries
    set_title(S[5], "DATA AUDIT & MODELLING CHALLENGES")
    body(S[5], [
        "High dimensionality vs sample size: 701 columns for 173 subjects; unconstrained selection over 675 FreeSurfer fields overfits.",
        "Audit discovery #1 (Workbook age artifact): 5-year bin '30-34' was drag-filled in Excel to '30-35'…'30-58' (37 strings), causing raw one-hot demographic models to overfit below chance (AUC 0.495); fixed via numeric bin midpoints.",
        "Audit discovery #2 (Spectrum bias): restricting to PCC-only (n = 88) drops 38 Unimpaired Post-COVID controls who all have MoCA scores; full post-COVID cohort gives n = 127 (Stage 1) and n = 126 (Stage 2).",
        "Leakage prevention: Stage 1 excludes syndrome-defining subjective flags (attention/memory/fatigue); Stage 2 excludes MoCA & cognitive complaints; all imputation/scaling fitted strictly inside CV folds.",
        "Cross-sectional limit: single 9-month visit; longitudinal prognosis requires paired follow-up cohorts (e.g., Geneva COVID-COG).",
    ], 16.5)

    # 7 Methodology
    body(S[6], [
        "Cohort (Hosp et al. [15]): 127 post-COVID participants (89 PCC, 38 UPC); 126 with MoCA (43 MoCA < 26, 83 MoCA ≥ 26).",
        "Prespecified MRI features (30): 6 global DMI fractions + 24 literature-defined limbic/orbitofrontal/DMN FreeSurfer ROIs [1], [3].",
        "Classifier: fold-safe median imputation + z-score → class-balanced L2 logistic regression (strong ridge penalty C = 0.04 for p = 30–36).",
    ], 15.5, box=(L, TOP, W, 1850000))
    S[6].shapes.add_picture(str(FIG / "pipeline.png"), Emu(L + 800000), Emu(3250000), width=Emu(9400000))
    caption(S[6], "Figure 1: Two-stage leakage-safe pipeline implemented in scripts/demo.py and Google Colab.", L, 5600000, W, 12)

    # 8 Experiments
    body(S[7], [
        "Validation protocol: stratified 5-fold CV repeated 10 times (50 held-out folds, seed 2026).",
        "Stage 1 (Syndrome Diagnosis, n = 127): Pure Brain MRI (6 DMI) vs Multimodal Objective (6 DMI + cleaned Age/Sex + Acute Severity + Sniffin' Sticks Olfaction).",
        "Stage 2 (Cognitive Screening MoCA < 26): 4-step ablation — (1) Naive 6-DMI on PCC-only (n = 88) → (2) Full post-COVID cohort (n = 126) → (3) +24 Literature Cortical/Limbic ROIs (MRI-only) → (4) +6 Non-cognitive clinical markers (Age, Sex, Olfaction, GDS, WEIMuS).",
        "Operating-point & calibration study: nested 4-fold inner CV selects threshold for ≥ 0.80 sensitivity without touching test folds.",
        "Live Colab demonstration: trains Stage 1 & Stage 2 pipelines and scores resilient, median and vulnerable patient profiles.",
    ], 16.5)

    # 9 Results (+ second slide)
    S[8].placeholders[1]._element.getparent().remove(S[8].placeholders[1]._element)
    set_title(S[8], "RESULTS (1/2): TWO-STAGE & ABLATION STUDY")
    table(S[8], [("Stage & Model (50-fold CV)", "ROC-AUC", "Bal. Acc.", "Sensitivity", "Specificity", "Brier")] + C.RESULTS,
          [3250000, 1650000, 1550000, 1550000, 1550000, 1440000], 600000, 1200000, 11, 305000)
    S[8].shapes.add_picture(str(FIG / "model_comparison.png"), Emu(550000), Emu(3450000), height=Emu(2950000))
    caption(S[8],
            "Key Progression (5-fold × 10 repeats):\n"
            "• Stage 1 Diagnosis reaches 0.738 AUC from 6 DMI MRI measures alone, and 0.818 with objective olfaction.\n"
            "• Stage 2 Cognitive Screening rises from 0.554 (naive global DMI, n=88) → 0.659 (MRI-only with 24 limbic/DMN ROIs) → 0.722 (multimodal), cutting fold SD from 0.120 to 0.074 and beating majority Brier (0.212 vs 0.225).",
            5950000, 3550000, 5600000, 13)

    res2 = new_slide_after(prs, S[8], "RESULTS (2/2): THRESHOLD, DEMO & BIOMARKERS")
    res2.shapes.add_picture(str(FIG / "threshold_tradeoff.png"), Emu(480000), Emu(1280000), height=Emu(2950000))
    caption(res2, "Nested ≥0.80 sensitivity tuning achieves 0.821 sensitivity while MORE THAN TRIPLING specificity from 0.137 (naive pilot) to 0.472 (Bal. Acc. 0.646). Default t = 0.50 yields 0.703 specificity.",
            480000, 4300000, 5100000, 12)
    table(res2, [("Patient Profile (Colab Demo)", "S1 PCC", "S2 MoCA<26", "Screen Flag")] + C.SAMPLES,
          [2250000, 1000000, 1150000, 1350000], 5800000, 1280000, 10.5, 340000)
    caption(res2, "Top Standardized Biomarker Weights (Stage 1 & Stage 2):", 5800000, 2730000, 5700000, 11.5, True)
    table(res2, [("Biomarker / Brain Region", "Std. Weight & Role")] + C.TOP_WEIGHTS,
          [3450000, 2300000], 5800000, 3080000, 9.8, 270000)

    # 10 Discussion
    body(S[9], [
        "Why naive global MRI struggled (0.554 AUC): averaging across whole gray/white matter washes out focal atrophy, and restricting to PCC-only (n = 88) truncated biological variance.",
        "Regional neurobiology matters: adding 24 literature-prespecified limbic & DMN ROIs lifts MRI-only cognitive screening to 0.659 AUC—driven by bilateral Precuneus, Superior Parietal and Cingulate thinning, matching UK Biobank & Seo et al. [1], [3].",
        "Microstructure marks the syndrome: whole-brain DMI alone separates PCC from unimpaired post-COVID controls at 0.738 AUC (elevated WM free-water +0.54, reduced GM extra-neurite −0.36), rising to 0.818 with objective olfaction.",
        "Multimodal clinical value: combining regional/DMI MRI with non-cognitive clinical markers reaches 0.722 AUC and triples specificity (0.14 → 0.47) at an 82%-sensitivity screening operating point.",
        "Scientific honesty: all gains come from leak-free preprocessing, data cleaning and prespecified neuroanatomy—not post-hoc overfitting.",
    ], 16)

    # 11 Conclusion and future work
    body(S[10], [
        "Delivered an end-to-end, reproducible Two-Stage Post-Viral Brain MRI framework: dataset audit, age-artifact fix, 50-fold ablation study, nested threshold analysis, and interactive Google Colab demo.",
        "Substantial, leak-free gains over initial pilot: Stage 1 PCC Diagnosis reaches 0.738 AUC (pure MRI) and 0.818 (multimodal); Stage 2 MoCA < 26 Screening improves from 0.554 → 0.659 (MRI-only) → 0.722 (multimodal).",
        "Future roadmap:",
        ("Longitudinal prognosis on paired baseline-MRI / follow-up-cognition cohorts (Geneva COVID-COG, UK Biobank re-imaging).", 1),
        ("Voxel-wise / tract-level DMI parcellation and non-linear ensembles with SHAP interpretability on larger multi-centre data.", 1),
        ("External clinical validation and Platt/isotonic probability recalibration before clinical triage deployment.", 1),
    ], 18)

    # 12 References
    body(S[11], [f"[{i}] {r}" for i, r in enumerate(C.REFS, 1)], 10, box=(L, 1250000, W, 5000000))
    for p in S[11].placeholders[1].text_frame.paragraphs:
        pPr = p._p.get_or_add_pPr()
        pPr.set("marL", "0")
        pPr.set("indent", "0")
        for e in pPr.findall("{http://schemas.openxmlformats.org/drawingml/2006/main}buNone"):
            pPr.remove(e)
        from lxml import etree
        etree.SubElement(pPr, "{http://schemas.openxmlformats.org/drawingml/2006/main}buNone")

    ns = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
    for n, sl in enumerate(prs.slides):   # refresh cached slide numbers (template numbers start at 1 on slide 2)
        for fld in sl._element.iter(ns + "fld"):
            if fld.get("type") == "slidenum":
                for t in fld.iter(ns + "t"):
                    t.text = str(n)
    Path(OUT).parent.mkdir(exist_ok=True)
    prs.save(OUT)
    print("saved", OUT)


if __name__ == "__main__":
    main()
