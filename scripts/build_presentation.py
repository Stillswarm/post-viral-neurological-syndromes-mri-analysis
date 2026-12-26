#!/usr/bin/env python3
"""Fill the IIIT Ranchi PPT template with the project content."""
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
        r = p.add_run(); r.text = text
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
            c = tbl.cell(i, j); c.text = str(val)
            c.margin_left = c.margin_right = Emu(50000); c.margin_top = c.margin_bottom = Emu(20000)
            for p in c.text_frame.paragraphs:
                for r in p.runs:
                    r.font.size = Pt(size); r.font.bold = (i == 0)
                    r.font.color.rgb = RGBColor(255, 255, 255) if i == 0 else RGBColor(0, 0, 0)
            c.fill.solid(); c.fill.fore_color.rgb = NAVY if i == 0 else (RGBColor(0xE9, 0xEE, 0xF6) if i % 2 else RGBColor(255, 255, 255))
    return shape


def caption(slide, text, left, top, width, size=12, bold=False):
    tb = slide.shapes.add_textbox(Emu(left), Emu(top), Emu(width), Emu(400000))
    tb.text_frame.word_wrap = True
    p = tb.text_frame.paragraphs[0]; r = p.add_run(); r.text = text
    r.font.size = Pt(size); r.font.bold = bold
    return tb


def set_title(slide, text):
    runs = slide.shapes.title.text_frame.paragraphs[0].runs
    runs[0].text = text
    for r in runs[1:]: r.text = ""


def new_slide_after(prs, ref, title):
    s = prs.slides.add_slide(ref.slide_layout)
    s.shapes.title._element.getparent().remove(s.shapes.title._element)
    t = copy.deepcopy(ref.shapes.title._element); s.shapes._spTree.append(t)
    set_title(s, title)
    for sh in ref.shapes:  # copy slide-number placeholder
        if sh.is_placeholder and sh.placeholder_format.type is not None and "SLIDE_NUMBER" in str(sh.placeholder_format.type):
            s.shapes._spTree.append(copy.deepcopy(sh._element))
    lst = prs.slides._sldIdLst
    ids = list(lst); new = ids[-1]; lst.remove(new)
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
        if t.startswith("Major/Minor"): new = "Minor Project Presentation"
        elif t.startswith("----"): new = C.TITLE.upper()
        elif t.startswith("Name"): new = next(names)
        elif t.startswith("Prof."): new = C.SUPERVISOR
        elif t.startswith("Dept."): new = C.DEPARTMENT
        if new and p.runs:
            p.runs[0].text = new
            for r in p.runs[1:]: r.text = ""
            if t.startswith("----"): p.runs[0].font.size = Pt(20)

    blanks = [p for p in tb.text_frame.paragraphs if not p.text.strip()]
    for p in blanks[-2:-1]: p._p.getparent().remove(p._p)

    # 3 Problem statement
    drop(S[2], [sh for sh in S[2].shapes if not sh.is_placeholder])
    body(S[2], [
        "Persistent “brain fog”, memory and attention problems follow some viral infections (post-COVID condition).",
        "Self-report does not reliably match measured impairment; cognitive testing (MoCA) is slow and subjective.",
        "Question: can a small, interpretable model on MRI-derived features screen for impaired cognition (MoCA < 26)?",
        "Formulation:  y = 1 if MoCA < 26 else 0;   p(y=1 | x) = σ(wᵀx + b),   σ(z) = 1 / (1 + e⁻ᶻ),   x ∈ ℝ⁶",
        "Scope: concurrent screening is implemented and tested; predicting later cognition needs follow-up data (future work).",
    ], 18)

    # 4 Introduction
    drop(S[3], [sh for sh in S[3].shapes if not sh.is_placeholder])
    body(S[3], [
        "Post-COVID condition (PCC): symptoms persisting months after infection; fatigue and cognitive complaints are common [8], [9].",
        "Diffusion microstructure imaging (DMI) splits tissue signal into extra-neurite, intra-neurite and CSF fractions [11].",
        "Montreal Cognitive Assessment (MoCA): 30-point screen; score < 26 flags possible impairment [10].",
        "Prior work shows group-level MRI differences in PCC [3], [4]; individual-level prediction remains open.",
        "This project: a regularised logistic-regression pilot on six whole-brain DMI measures, plus a reproducible Colab demo.",
    ], 18)

    # 5 Literature survey (table across two slides)
    drop(S[4], [sh for sh in S[4].shapes if sh.name == "Picture 6"])
    hdr = ("Ref", "Study", "Data / method", "Main finding", "Limitation")
    wd = [450000, 1650000, 2900000, 3200000, 2790000]
    S[4].placeholders[1].text_frame.clear()
    S[4].placeholders[1]._element.getparent().remove(S[4].placeholders[1]._element)
    set_title(S[4], "LITERATURE SURVEY (1/2)")
    table(S[4], [hdr] + [(f"[{r[0]}]",) + r[1:] for r in C.LIT[:5]], wd, 600000, TOP, 11, 700000)
    lit2 = new_slide_after(prs, S[4], "LITERATURE SURVEY (2/2)")
    table(lit2, [hdr] + [(f"[{r[0]}]",) + r[1:] for r in C.LIT[5:]], wd, 600000, TOP, 11, 700000)
    caption(lit2, "Gap: group-level MRI differences are well documented, but small-sample individual-level screening and "
            "MRI-to-later-cognition prediction are rarely tested with independent validation.", 600000, 5400000, W, 14, True)

    # 6 Challenges & limitations
    body(S[5], [
        "Small sample: only 88 labelled post-COVID records versus 701 candidate fields, so features must be few and regularised.",
        "Cross-sectional data: one visit about nine months after infection; later cognition cannot be predicted from it.",
        "No participant ID in the public workbook, so subject-level split checks are not possible.",
        "MoCA < 26 is a screening label, not a diagnosis; one post-COVID record has a missing score.",
        "Single-centre cohort and no independent external validation yet.",
        "Candidate follow-up cohorts (Geneva COVID-COG, UK Biobank re-imaging) need data-use approval.",
    ], 18)

    # 7 Methodology
    body(S[6], [
        "Data: Hosp et al. public workbook (173 records: 89 PCC, 38 unimpaired post-COVID, 46 healthy); PCC with MoCA → n = 88 (36 positive, 52 negative).",
        "Features: six whole-brain DMI fractions (gray/white matter × extra-neurite, CSF, intra-neurite).",
        "Model: z-score scaling → L2-regularised logistic regression (C = 1).   Loss:  −Σ[ y log p + (1−y) log(1−p) ] + (1/2C)‖w‖²",
    ], 16, box=(L, TOP, W, 1900000))
    S[6].shapes.add_picture(str(FIG / "pipeline.png"), Emu(L + 1300000), Emu(3300000), width=Emu(8400000))
    caption(S[6], "Figure 1: End-to-end pipeline (scripts/demo.py). The model runs on Google Colab.", L, 5600000, W, 12)

    # 8 Experiments
    body(S[7], [
        "Validation: stratified 5-fold cross-validation repeated 10 times (50 held-out folds, seed 2026); scaling fitted inside each training fold.",
        "Comparators: majority class, age/sex only, DMI + age/sex, DMI only.",
        "Metrics: ROC-AUC, balanced accuracy = (Sens + Spec)/2, sensitivity = TP/(TP+FN), specificity = TN/(TN+FP), Brier = mean (p − y)².",
        "Threshold study: nested CV picks the highest threshold with ≥ 0.80 sensitivity on each training fold only, then tests it on the held-out fold.",
        "Calibration: mean predicted risk minus observed rate, and 4-bin expected calibration error.",
        "Demo: model trained on all 88 records, then scored on three sample inputs built from cohort mean ± 1.5 SD.",
    ], 17)

    # 9 Results (+ second slide)
    S[8].placeholders[1]._element.getparent().remove(S[8].placeholders[1]._element)
    set_title(S[8], "RESULTS (1/2): MODEL COMPARISON")
    table(S[8], [("Model", "ROC-AUC", "Balanced acc.", "Sensitivity", "Specificity", "Brier")] + C.RESULTS,
          [2300000, 1750000, 1750000, 1750000, 1750000, 1690000], 600000, TOP, 12, 380000)
    S[8].shapes.add_picture(str(FIG / "model_comparison.png"), Emu(600000), Emu(3350000), height=Emu(3000000))
    caption(S[8], "Values: mean ± SD over 50 folds (5-fold × 10). ROC-AUC of the DMI model is about 0.55, close to chance (0.5). "
            "Adding age and sex did not help.", 5500000, 3700000, 6000000, 14)
    res2 = new_slide_after(prs, S[8], "RESULTS (2/2): THRESHOLD AND DEMO")
    res2.shapes.add_picture(str(FIG / "threshold_tradeoff.png"), Emu(500000), Emu(1300000), height=Emu(2900000))
    caption(res2, "Tuning the threshold for 0.80 sensitivity (achieved: 0.816) drops specificity to 0.14; Brier 0.249 vs 0.242 for the majority reference.",
            500000, 4300000, 4900000, 12)
    table(res2, [("Sample input", "Risk of MoCA < 26", "Flag")] + C.SAMPLES, [2300000, 1500000, 1500000], 6000000, 1450000, 12, 420000)
    caption(res2, "Colab demo output (models/screening_model.joblib).", 6000000, 3250000, 5300000, 12)
    table(res2, [("Feature (standardised)", "Coefficient")] + [(f[1], f[2]) for f in C.FEATURES],
          [3500000, 1800000], 6000000, 3650000, 10, 290000)

    # 10 Discussion
    body(S[9], [
        "The six global DMI measures carry little signal for concurrent MoCA screening: ROC-AUC 0.55 ± 0.12, versus 0.50 for chance.",
        "Folds vary widely (SD ≈ 0.12) because n = 88; fold SDs are descriptive, not confidence intervals.",
        "A high-sensitivity operating point is reachable but gives many false alarms (specificity 0.14), so the model is unsuitable for screening.",
        "Largest coefficients: white-matter CSF fraction (+0.41) and gray-matter intra-neurite fraction (+0.25); interpretation is exploratory.",
        "Consistent with the literature: MRI shows group-level differences [3], [4] while individual prediction is still hard [2].",
        "Likely causes: whole-brain averages hide regional effects; small, single-centre data; concurrent rather than prognostic design.",
    ], 17)

    # 11 Conclusion and future work
    body(S[10], [
        "Delivered: dataset audit, reproducible screening baseline, nested threshold/calibration study, and a Colab demo that trains and predicts on sample inputs.",
        "Honest finding: a compact DMI model is close to chance for concurrent MoCA screening; it is a demonstration of the pipeline, not a clinical tool.",
        "Future work:",
        ("Regional features (FreeSurfer morphometry) with elastic-net selection; tree ensembles and SHAP explanations.", 1),
        ("Paired baseline-MRI / follow-up-cognition data (e.g., Geneva COVID-COG) to predict later cognition.", 1),
        ("Independent external validation and clinician input on the operating threshold.", 1),
    ], 20)

    # 12 References
    body(S[11], [f"[{i}] {r}" for i, r in enumerate(C.REFS, 1)], 10, box=(L, 1250000, W, 5000000))
    for p in S[11].placeholders[1].text_frame.paragraphs:
        pPr = p._p.get_or_add_pPr(); pPr.set("marL", "0"); pPr.set("indent", "0")
        for e in pPr.findall("{http://schemas.openxmlformats.org/drawingml/2006/main}buNone"): pPr.remove(e)
        from lxml import etree
        etree.SubElement(pPr, "{http://schemas.openxmlformats.org/drawingml/2006/main}buNone")

    ns = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
    for n, sl in enumerate(prs.slides):   # refresh cached slide numbers (template numbers start at 1 on slide 2)
        for fld in sl._element.iter(ns + "fld"):
            if fld.get("type") == "slidenum":
                for t in fld.iter(ns + "t"): t.text = str(n)
    Path(OUT).parent.mkdir(exist_ok=True)
    prs.save(OUT)
    print("saved", OUT)


if __name__ == "__main__":
    main()
