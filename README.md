# Early Diagnosis and Cognitive Outcome Prediction of Post-Viral Neurological Syndromes Using Brain MRI Analysis

This repository contains the reproducible code, dataset audit, presentation slides, B.Tech minor project report, and interactive Google Colab demonstration for a **two-stage, leakage-safe brain MRI analysis workflow** in post-COVID neurological syndrome (`n = 127` post-COVID participants from Hosp et al., Dryad `10.5061/dryad.kkwh70s9g`).

## Key Findings (5-fold × 10-repeat Stratified CV, 50 Held-Out Folds)

1. **Stage 1 — Early Diagnosis / Post-COVID Syndrome Identification (`PCC` vs `Unimpaired Post-COVID`, `n = 127`)**:
   - **Pure Brain MRI (6 whole-brain DMI microstructure measures):** **ROC-AUC = 0.738 ± 0.086** (Balanced Accuracy **0.673**)
   - **MRI + Demographics, Acute Severity & Objective Sniffin' Sticks Olfaction:** **ROC-AUC = 0.818 ± 0.060** (Balanced Accuracy **0.719**, Brier **0.178** vs **0.210** majority reference)
2. **Stage 2 — Objective Cognitive Impairment Screening (`MoCA < 26`, `n = 126` MoCA-labeled post-COVID cohort)**:
   - **Initial PCC-only global baseline (`n = 88`, 6 DMI):** `ROC-AUC = 0.554 ± 0.120` (also uncovered and fixed an Excel drag-fill artifact in the public workbook's `age` column that previously degraded one-hot demographic models to `0.495`)
   - **Full Post-COVID cohort (`n = 126`, 6 DMI):** `ROC-AUC = 0.615 ± 0.108`
   - **MRI-Only (6 DMI + 24 literature-prespecified limbic/DMN FreeSurfer ROIs):** **ROC-AUC = 0.659 ± 0.091** (Balanced Accuracy **0.601**)
   - **Multimodal (30 MRI features + 6 non-cognitive clinical markers):** **ROC-AUC = 0.722 ± 0.074** (Balanced Accuracy **0.648**; nested 80%-sensitivity screening threshold triples specificity from `0.137` → **`0.472`**)

*All results are internal cross-validated estimates on a single cross-sectional cohort; external and longitudinal validation are required before any clinical use.*

## Quick demo (Google Colab)

Open `notebooks/demo_colab.ipynb` in [Colab](https://colab.research.google.com/github/Stillswarm/post-viral-neurological-syndromes-mri-analysis/blob/main/notebooks/demo_colab.ipynb) and choose **Runtime > Run all**. It downloads the verified public dataset from Zenodo, runs the Stage 1 and Stage 2 cross-validation ablation, saves the trained models, and scores three representative patient profiles plus an interactive risk-calculator cell.

Locally:
```sh
pip install -r requirements-model.txt
python scripts/demo.py
```

## Report and presentation

- `presentation/Minor_Project_Presentation.pptx` — final presentation (IIIT Ranchi template).
- `report/BTech_Minor_Project_Report.docx` — project report (IIIT Ranchi B.Tech thesis format).
- `scripts/audit_dataset.py` — local, aggregate-only workbook audit; participant data remain local.
- `scripts/train_screening_baseline.py` — 50-fold evaluation for Stage 1 diagnosis and Stage 2 cognitive-screening ablation.
- `scripts/evaluate_threshold_calibration.py` — nested CV threshold selection and calibration analysis.
- Rebuild slides & figures: `PYTHONPATH=scripts python scripts/make_figures.py && PYTHONPATH=scripts python scripts/build_presentation.py`

## Project team

- **Researchers:** Abhinav Kr Srivastava (2023UG1070), Aishwary Dixit (2023UG1049)
- **Faculty advisor:** Dr. Dhiran Kumar Mahto

## Supporting reports

- Dataset provenance & verification: [`data/README.md`](data/README.md) and [`reports/dataset-audit.md`](reports/dataset-audit.md)
- Two-stage modeling & ablation study: [`reports/screening-baseline.md`](reports/screening-baseline.md)
- Nested threshold & calibration analysis: [`reports/threshold-calibration.md`](reports/threshold-calibration.md)
- Candidate longitudinal cohorts for future prognosis: [`reports/longitudinal-cohort-review.md`](reports/longitudinal-cohort-review.md)
