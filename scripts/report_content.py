"""Shared text used by the presentation and thesis builders."""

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
    (3, "Douaud et al., 2022", "785 UK Biobank participants; repeat MRI", "Infection linked to brain-structure change and greater average cognitive decline.", "Group-level; no individual forecast of later cognition."),
    (4, "Hosp et al., 2024", "89 post-COVID patients; diffusion microstructure imaging (DMI)", "Microstructure related to cognition, smell and fatigue.", "Single centre; concurrent assessment."),
    (5, "Greene et al., 2024", "Long-COVID cognitive impairment; contrast MRI and blood markers", "Blood–brain-barrier disruption and systemic inflammation.", "Small cohort; mechanism study, not a predictor."),
    (1, "Seo et al., 2025", "269 infected participants; regional MRI + biomarkers", "Cognitive impairment tied to regional MRI and biomarker differences.", "Cross-sectional analysis."),
    (2, "Rau et al., 2025", "127 infected participants; diffusion features", "Classified current post-COVID condition (AUROC 0.95).", "Small test group; different target (diagnosis)."),
    (6, "Hedström et al., 2026", "Post-COVID patients after mild infection; brain connectivity", "Connectivity related to cognitive function.", "Association study; not a forecasting model."),
    (7, "Walders et al., 2026", "Three-year longitudinal cohort; ML on clinical, neuropsychological and fluid markers", "Longitudinal modelling of post-COVID condition.", "MRI not among the listed marker groups."),
    (8, "Nalbandian et al., 2021", "Narrative review", "Describes multi-organ post-acute COVID-19 syndrome.", "No predictive modelling."),
    (9, "Davis et al., 2023", "Narrative review", "Summarises long-COVID findings and mechanisms.", "No predictive modelling."),
    (10, "Nasreddine et al., 2005", "Validation of the MoCA test", "Brief cognitive screen; score < 26 flags possible impairment.", "Screening tool, not a diagnosis."),
]

RESULTS = [  # model, AUC, BalAcc, Sens, Spec, Brier  (reports/screening-baseline.md)
    ("Majority baseline", "0.500", "0.500", "0.000", "1.000", "0.242"),
    ("Six DMI features", "0.554 ± 0.120", "0.552 ± 0.083", "0.323 ± 0.124", "0.781 ± 0.126", "0.249 ± 0.030"),
    ("DMI + age/sex", "0.495 ± 0.110", "0.530 ± 0.092", "0.333 ± 0.144", "0.726 ± 0.116", "0.273 ± 0.032"),
    ("Age/sex only", "0.420 ± 0.106", "0.453 ± 0.094", "0.159 ± 0.141", "0.748 ± 0.165", "0.271 ± 0.023"),
]
SAMPLES = [  # input, predicted risk, flag (scripts/demo.py)
    ("A: cohort-average values", "0.404", "screen-negative"),
    ("B: every measure −1.5 SD", "0.298", "screen-negative"),
    ("C: every measure +1.5 SD", "0.520", "screen-positive"),
]
FEATURES = [
    ("total_gm_extra", "Gray matter, extra-neurite fraction", "−0.039"),
    ("total_gm_csf", "Gray matter, CSF fraction", "−0.141"),
    ("total_gm_intra", "Gray matter, intra-neurite fraction", "+0.252"),
    ("total_wm_extra", "White matter, extra-neurite fraction", "−0.164"),
    ("total_wm_csf", "White matter, CSF fraction", "+0.405"),
    ("total_wm_intra", "White matter, intra-neurite fraction", "−0.001"),
]
