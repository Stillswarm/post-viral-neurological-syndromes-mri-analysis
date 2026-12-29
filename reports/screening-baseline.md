# Two-Stage Post-COVID MRI Diagnosis and Cognitive-Screening Ablation

**Data:** Dryad dataset `10.5061/dryad.kkwh70s9g` (`Dryad_final.xlsx`, SHA-256 recorded in [`dataset-audit.md`](dataset-audit.md)).  
**Post-COVID cohort:** 127 SARS-CoV-2 convalescent participants (`89 PCC`, `38 Unimpaired Post-COVID [UPC]`); 126 have MoCA scores (`43 MoCA < 26`, `83 MoCA ≥ 26`; one PCC MoCA missing). The 46 Healthy Non-COVID Controls (`HNC`) lack MoCA scores and are excluded from post-COVID screening tasks.

## Protocol & Data-Hygiene Controls

- **Validation:** 5-fold stratified cross-validation repeated 10 times (50 held-out folds, `seed = 2026`). Median imputation and z-score standardization are fitted strictly inside each training fold.
- **Workbook age-bin correction:** In `Dryad_final.xlsx`, the 5-year bin `'30-34'` contains an Excel drag-fill artifact (`'30-35'` through `'30-58'`), inflating `age` to 37 distinct strings. One-hot encoding raw `age` on `n = 88` caused severe sparse overfitting (`ROC-AUC = 0.495` when added to DMI). Parsing 5-year bins cleanly to numeric midpoints resolves this artifact.
- **Stage 1 (Early Diagnosis / Syndrome Identification, `n = 127`):** Classify `PCC` (`n = 89`) vs `UPC` (`n = 38`) using (a) pure brain MRI (6 whole-brain DMI measures, balanced L2 `C = 0.5`), and (b) objective multimodal inputs adding cleaned age, sex, acute COVID severity, initial acute smell loss (`olf_imp_ini`), and objective Sniffin' Sticks olfaction (`olfaction`, 0–12), balanced L2 `C = 0.2`. Subjective complaint flags that define PCC (`attention`, `memory`, `fatigue`, `disability`) are strictly excluded to prevent circularity.
- **Stage 2 (Cognitive Outcome / Impairment Screening, `MoCA < 26`):** Structured ablation from the initial PCC-only 6-DMI pilot (`n = 88`) to the full MoCA-labeled post-COVID cohort (`n = 126`), incorporating **24 literature-prespecified limbic and frontoparietal/DMN FreeSurfer ROIs** (bilateral orbitofrontal, parahippocampal, entorhinal, insula, cingulate, precuneus, parietal cortical thickness + hippocampal volume; Douaud et al., *Nature* 2022; Seo et al., *Nature Communications* 2025) and 6 non-cognitive clinical markers (`age_clean`, `sex_male`, `olf_imp_ini`, `olfaction`, `gds`, `weimus_g`), balanced L2 `C = 0.04`.

## Stage 1 Results: Post-COVID Syndrome Identification (`PCC` vs `UPC`, `n = 127`)

| Model | ROC-AUC | Balanced accuracy | Sensitivity | Specificity | Brier score |
| --- | ---: | ---: | ---: | ---: | ---: |
| Majority baseline | 0.500 | 0.500 | 1.000 | 0.000 | 0.210 |
| Pure Brain MRI (6 DMI features) | **0.738 ± 0.086** | **0.673 ± 0.091** | 0.653 ± 0.114 | 0.693 ± 0.155 | 0.213 ± 0.035 |
| MRI + Objective Olfaction & Demographics | **0.818 ± 0.060** | **0.719 ± 0.070** | 0.702 ± 0.119 | 0.735 ± 0.140 | **0.178 ± 0.035** |

## Stage 2 Results: Objective Cognitive Screening (`MoCA < 26`)

| Model / Ablation Tier | Cohort (`n`) | ROC-AUC | Balanced accuracy | Sensitivity | Specificity | Brier score |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Majority baseline | 126 | 0.500 | 0.500 | 0.000 | 1.000 | 0.225 |
| Legacy DMI + raw one-hot age (artifact) | 88 | 0.495 ± 0.110 | 0.530 ± 0.092 | 0.333 ± 0.144 | 0.726 ± 0.116 | 0.273 ± 0.032 |
| Naive global baseline (6 DMI, PCC-only) | 88 | 0.554 ± 0.120 | 0.555 ± 0.090 | 0.314 ± 0.131 | 0.796 ± 0.125 | 0.249 ± 0.030 |
| Full post-COVID cohort (6 DMI) | 126 | 0.615 ± 0.108 | 0.566 ± 0.090 | 0.510 ± 0.157 | 0.623 ± 0.123 | 0.241 ± 0.020 |
| **MRI-only:** 6 DMI + 24 Literature ROIs | 126 | **0.659 ± 0.091** | **0.601 ± 0.091** | 0.532 ± 0.171 | 0.671 ± 0.121 | 0.228 ± 0.022 |
| **Multimodal:** MRI (30) + Non-Cog Clinical (6) | 126 | **0.722 ± 0.074** | **0.648 ± 0.088** | **0.593 ± 0.161** | **0.703 ± 0.101** | **0.212 ± 0.022** |

Values are 50-fold mean ± SD (`5-fold × 10 repeats`). Resolving spectrum restriction (`n = 88 → 126`), incorporating literature-prespecified limbic/DMN cortical regions, and adding non-cognitive clinical markers increases cognitive-screening ROC-AUC from **0.554 → 0.722**, cuts fold variability from `±0.120` to `±0.074`, and improves Brier score below the majority reference (`0.212` vs `0.225`).

## Limitations

- Single-center cross-sectional cohort (`n = 127` post-COVID); longitudinal prognosis requires paired baseline-MRI and follow-up cognition (see [`longitudinal-cohort-review.md`](longitudinal-cohort-review.md)).
- No explicit participant ID column in the public workbook (one scan per participant per source study).
- Fold SDs across repeated CV measure resampling stability, not independent confidence intervals. External validation is required before clinical deployment.

## Reproduce

```sh
python scripts/train_screening_baseline.py
```
