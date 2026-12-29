# Threshold selection and calibration check

**Model:** Balanced L2 logistic regression (`C = 0.04`) on 36 features (6 whole-brain DMI + 24 literature-prespecified limbic/DMN FreeSurfer ROIs + 6 non-cognitive clinical markers).  
**Task:** Concurrent `MoCA < 26` screening across the MoCA-labeled post-COVID cohort (`n = 126`; `43 positive`, `83 negative`).  
**Protocol:** 5 outer stratified folds repeated 10 times (50 outer folds, `seed = 2026`); each outer training set uses 4-fold inner cross-validated probabilities to select the highest threshold achieving at least `0.80` sensitivity. Test-fold labels are never used during threshold selection.

## Results (Upgraded Multimodal Model vs Initial Naive Pilot)

| Measure | Initial Naive Pilot (6 DMI, `n = 88`) | Upgraded Multimodal (`n = 126`, `t = 0.50`) | Upgraded Multimodal (`n = 126`, Nested `0.80` Sens.) |
| --- | ---: | ---: | ---: |
| Selected threshold | 0.275 ± 0.037 | 0.500 (fixed) | **0.395 ± 0.032** (range 0.333–0.462) |
| Outer-fold ROC-AUC | 0.554 ± 0.120 | **0.722 ± 0.074** | **0.722 ± 0.074** |
| Outer-fold sensitivity | 0.816 ± 0.166 | 0.593 ± 0.161 | **0.821 ± 0.146** |
| Outer-fold specificity | 0.137 ± 0.130 | **0.703 ± 0.101** | **0.472 ± 0.141** |
| Outer-fold balanced accuracy | 0.477 ± 0.080 | **0.648 ± 0.088** | **0.646 ± 0.067** |
| Brier score (out-of-fold) | 0.249 ± 0.008 | **0.212 ± 0.005** | **0.212 ± 0.005** |

## Interpretation

In the initial 6-feature PCC-only pilot (`ROC-AUC = 0.554`), tuning for 80% sensitivity collapsed specificity to **0.137** (balanced accuracy **0.477**, below chance). In the upgraded 36-feature multimodal model (`ROC-AUC = 0.722`), nested threshold selection achieves **0.821 sensitivity** while **more than tripling specificity to 0.472** (maintaining a balanced accuracy of **0.646**), and achieves **0.703 specificity / 0.593 sensitivity** at the default `0.50` operating point. Because inverse-prevalence class weighting shifts mean predicted probabilities upward (`+0.117` above raw prevalence `34.1%`, 4-bin ECE `0.117`), probabilities function best as relative risk rankings rather than uncalibrated prevalence estimates; Platt/isotonic recalibration on an external cohort is recommended prior to clinical use.

## Reproduce

```sh
PYTHONPATH=scripts python scripts/evaluate_threshold_calibration.py
```
