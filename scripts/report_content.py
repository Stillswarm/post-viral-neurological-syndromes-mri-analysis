"""Shared text and validated 50-fold metrics used by the presentation and thesis builders."""

TITLE = "Early Diagnosis and Cognitive Outcome Prediction of Post-Viral Neurological Syndromes Using Brain MRI Analysis"
STUDENTS = [("Abhinav Kr Srivastava", "2023UG1070"), ("Aishwary Dixit", "2023UG1049")]
SUPERVISOR = "Dr. Dhiran Kumar Mahto"
DEPARTMENT = "Department of Computer Science & Engineering"
SPECIALIZATION = "Data Science and Artificial Intelligence"

# IEEE-style references (numbering = order below)
REFS = [
    "D. Seo et al., “Distinct brain alterations and neurodegenerative processes in cognitive impairment associated with post-acute sequelae of COVID-19,” Nature Communications, 2025.",
    "A. Rau et al., “Cerebral microstructural alterations as an imaging biomarker for Post-COVID-condition,” 2025.",
    "G. Douaud et al., “SARS-CoV-2 is associated with changes in brain structure in UK Biobank,” Nature, vol. 604, pp. 697–707, 2022.",
    "J. A. Hosp et al., “Cerebral microstructural alterations in Post-COVID-condition are related to cognitive impairment, olfactory dysfunction and fatigue,” Nature Communications, vol. 15, art. 4256, 2024.",
    "C. Greene et al., “Blood–brain barrier disruption and sustained systemic inflammation in individuals with long COVID-associated cognitive impairment,” Nature Neuroscience, vol. 27, no. 3, 2024.",
    "S. Hedström et al., “Brain connectivity and its relation to cognitive function in patients with post-COVID 19 condition after mild infection,” 2026.",
    "J. Walders et al., “Longitudinal modeling of Post-COVID-19 condition over three years: A machine learning approach using clinical, neuropsychological, and fluid markers,” Scientific Reports, 2026.",
    "A. Nalbandian et al., “Post-acute COVID-19 syndrome,” Nature Medicine, vol. 27, pp. 601–615, 2021.",
    "H. E. Davis, L. McCorkell, J. M. Vogel and E. J. Topol, “Long COVID: major findings, mechanisms and recommendations,” Nature Reviews Microbiology, vol. 21, pp. 133–146, 2023.",
    "Z. S. Nasreddine et al., “The Montreal Cognitive Assessment, MoCA: a brief screening tool for mild cognitive impairment,” J. American Geriatrics Society, vol. 53, no. 4, pp. 695–699, 2005.",
    "M. Reisert, E. Kellner, B. Dhital, J. Hennig and V. G. Kiselev, “Disentangling micro from mesostructure by diffusion MRI: A Bayesian approach,” NeuroImage, vol. 147, pp. 964–975, 2017.",
    "F. Pedregosa et al., “Scikit-learn: Machine learning in Python,” Journal of Machine Learning Research, vol. 12, pp. 2825–2830, 2011.",
    "T. Hastie, R. Tibshirani and J. Friedman, The Elements of Statistical Learning, 2nd ed., Springer, 2009.",
    "D. W. Hosmer, S. Lemeshow and R. X. Sturdivant, Applied Logistic Regression, 3rd ed., Wiley, 2013.",
    "J. A. Hosp et al., “Cerebral microstructural alterations in Post-COVID-condition are related to cognitive impairment, olfactory dysfunction, and fatigue [Dataset],” Dryad, doi:10.5061/dryad.kkwh70s9g.",
]

# Literature survey rows: (ref no, study, data / method, main finding, limitation)
LIT = [
    (3, "Douaud et al., 2022", "785 UK Biobank participants; repeat MRI", "Limbic/orbitofrontal cortical loss and cognitive decline after SARS-CoV-2.", "Group-level; motivates our 24 prespecified cortical/limbic ROIs."),
    (4, "Hosp et al., 2024", "89 PCC, 38 UPC, 46 HNC; diffusion microstructure (DMI)", "Microstructure linked to cognition, olfaction and fatigue.", "Single centre; cross-sectional dataset audited here."),
    (5, "Greene et al., 2024", "Long-COVID cognitive impairment; contrast MRI and blood markers", "Blood–brain-barrier disruption and systemic inflammation.", "Small cohort; mechanism study, not a predictor."),
    (1, "Seo et al., 2025", "269 infected participants; regional MRI + biomarkers", "Cognitive deficit tied to frontoparietal/limbic cortical alterations.", "Cross-sectional; informs regional feature selection."),
    (2, "Rau et al., 2025", "127 infected participants; voxel/regional diffusion features", "Classified post-COVID condition (high internal AUROC).", "Small test split; diagnosis only, not MoCA screening."),
    (6, "Hedström et al., 2026", "Post-COVID patients after mild infection; brain connectivity", "Connectivity related to cognitive function.", "Association study; not a forecasting model."),
    (7, "Walders et al., 2026", "Three-year longitudinal cohort; ML on clinical and fluid markers", "Longitudinal modelling of post-COVID condition.", "MRI not among the listed marker groups."),
    (8, "Nalbandian et al., 2021", "Clinical review", "Describes multi-organ post-acute COVID-19 syndrome.", "No predictive modelling."),
    (9, "Davis et al., 2023", "Mechanistic review", "Summarises long-COVID mechanisms and lack of validated biomarkers.", "No predictive modelling."),
    (10, "Nasreddine et al., 2005", "Validation of the MoCA test", "30-point cognitive screen; score < 26 flags possible impairment.", "Screening cutoff, not a standalone clinical diagnosis."),
]

# Stage 1 (Syndrome Diagnosis, n=127) & Stage 2 (Cognitive Screening MoCA<26, n=88 -> 126) 50-fold CV results
STAGE1_RESULTS = [
    ("S1: Majority reference (n=127)", "0.500", "0.500", "1.000", "0.000", "0.210"),
    ("S1: Pure MRI (6 DMI features)", "0.738 ± 0.086", "0.673 ± 0.091", "0.653 ± 0.114", "0.693 ± 0.155", "0.213 ± 0.035"),
    ("S1: MRI + Objective Olfaction/Clin.", "0.818 ± 0.060", "0.719 ± 0.070", "0.702 ± 0.119", "0.735 ± 0.140", "0.178 ± 0.035"),
]

STAGE2_RESULTS = [
    ("S2: Naive 6-DMI (PCC-only, n=88)", "0.554 ± 0.120", "0.555 ± 0.090", "0.314 ± 0.131", "0.796 ± 0.125", "0.249 ± 0.030"),
    ("S2: Full cohort 6-DMI (n=126)", "0.615 ± 0.108", "0.566 ± 0.090", "0.510 ± 0.157", "0.623 ± 0.123", "0.241 ± 0.020"),
    ("S2: MRI-only (6 DMI + 24 Lit. ROIs)", "0.659 ± 0.091", "0.601 ± 0.091", "0.532 ± 0.171", "0.671 ± 0.121", "0.228 ± 0.022"),
    ("S2: Multimodal MRI + Non-Cog Clin.", "0.722 ± 0.074", "0.648 ± 0.088", "0.593 ± 0.161", "0.703 ± 0.101", "0.212 ± 0.022"),
]

RESULTS = STAGE1_RESULTS[1:] + STAGE2_RESULTS

SAMPLES = [  # Profile, Stage 1 PCC Prob, Stage 2 MoCA<26 Risk, Flag (scripts/demo.py)
    ("A: Cohort median baseline", "0.642", "0.469", "screen-negative"),
    ("B: Resilient (−0.30 SD risk)", "0.149", "0.162", "screen-negative"),
    ("C: Vulnerable (+0.30 SD risk)", "0.815", "0.741", "screen-positive"),
]

TOP_WEIGHTS = [
    ("S1: Objective Sniffin' Sticks olfaction", "−0.685 (protective)"),
    ("S1: White-matter CSF free-water (DMI)", "+0.541 (PCC risk)"),
    ("S1: Gray-matter extra-neurite (DMI)", "−0.363 (reduced in PCC)"),
    ("S2: Initial acute olfactory loss", "+0.297 (MoCA<26 risk)"),
    ("S2: GDS mood / depressive burden", "+0.249 (MoCA<26 risk)"),
    ("S2: Right Precuneus thickness (DMN)", "−0.191 (thinning risk)"),
    ("S2: Left Sup. Parietal thickness", "−0.190 (thinning risk)"),
    ("S2: Gray-matter intra-neurite (DMI)", "+0.153 (microstructure)"),
]

FEATURES = [
    ("total_gm_extra / csf / intra", "Whole-brain gray-matter DMI compartment fractions (3 features)", "Stage 1 & 2"),
    ("total_wm_extra / csf / intra", "Whole-brain white-matter DMI compartment fractions (3 features)", "Stage 1 & 2"),
    ("22 DKT Cortical Thickness ROIs", "Bilateral orbitofrontal, parahippocampal, entorhinal, insula, cingulate, precuneus, parietal [1],[3]", "Stage 2"),
    ("Bilateral Hippocampal Volumes", "FreeSurfer aseg Left & Right Hippocampus mm³ (2 features) [3]", "Stage 2"),
    ("Cleaned Age, Sex & Acute Severity", "Numeric midpoint age (fixes Excel 30-34 drag-fill bug), sex, acute severity", "Stage 1 & 2"),
    ("Objective Olfaction & Non-Cog Scales", "Sniffin' Sticks score (0–12), acute smell loss; GDS & WEIMuS in Stage 2", "Stage 1 / 2"),
]
