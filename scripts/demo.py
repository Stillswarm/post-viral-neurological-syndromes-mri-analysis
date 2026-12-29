#!/usr/bin/env python3
"""Demo: Two-Stage Post-COVID Brain MRI Diagnosis & Cognitive Screening Pipeline.

Stage 1: Early Diagnosis / Syndrome Identification (PCC vs Unimpaired Post-COVID, n=127)
  - Pure MRI (6 whole-brain DMI microstructure features)
  - Multimodal Objective (6 DMI + cleaned Age/Sex + Acute Severity + Sniffin' Sticks Olfaction)

Stage 2: Cognitive Impairment Screening (MoCA < 26 across Post-COVID cohort, n=126)
  - Ablation from naive PCC-only 6-DMI baseline (ROC-AUC ~0.55) to full post-COVID cohort,
    24 literature-prespecified limbic/DMN FreeSurfer ROIs, and non-cognitive clinical markers
    (ROC-AUC ~0.71).

Works locally or on Google Colab. Downloads the public dataset if missing.
EXPLORATORY RESEARCH DEMONSTRATION - not a validated clinical diagnostic device.
"""
from __future__ import annotations

import urllib.request
import warnings
from pathlib import Path

warnings.filterwarnings("ignore", category=FutureWarning)

import joblib
import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import balanced_accuracy_score, roc_auc_score
from sklearn.model_selection import RepeatedStratifiedKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

URL = "https://zenodo.org/records/10823138/files/Dryad_final.xlsx"
DATA = Path("data/raw/Dryad_final.xlsx")

DMI_FEATURES = [
    "total_gm_extra", "total_gm_csf", "total_gm_intra",
    "total_wm_extra", "total_wm_csf", "total_wm_intra",
]

# 24 literature-prespecified limbic & frontoparietal/DMN regions (Douaud et al. 2022; Seo et al. 2025)
LIT_ROIS = [
    "aseg.stats_Left-Hippocampus_Volume_mm3",
    "aseg.stats_Right-Hippocampus_Volume_mm3",
    "lh.aparc.DKTatlas.stats_entorhinal_ThickAvg",
    "lh.aparc.DKTatlas.stats_inferiorparietal_ThickAvg",
    "lh.aparc.DKTatlas.stats_insula_ThickAvg",
    "lh.aparc.DKTatlas.stats_isthmuscingulate_ThickAvg",
    "lh.aparc.DKTatlas.stats_lateralorbitofrontal_ThickAvg",
    "lh.aparc.DKTatlas.stats_medialorbitofrontal_ThickAvg",
    "lh.aparc.DKTatlas.stats_parahippocampal_ThickAvg",
    "lh.aparc.DKTatlas.stats_posteriorcingulate_ThickAvg",
    "lh.aparc.DKTatlas.stats_precuneus_ThickAvg",
    "lh.aparc.DKTatlas.stats_rostralanteriorcingulate_ThickAvg",
    "lh.aparc.DKTatlas.stats_superiorparietal_ThickAvg",
    "rh.aparc.DKTatlas.stats_entorhinal_ThickAvg",
    "rh.aparc.DKTatlas.stats_inferiorparietal_ThickAvg",
    "rh.aparc.DKTatlas.stats_insula_ThickAvg",
    "rh.aparc.DKTatlas.stats_isthmuscingulate_ThickAvg",
    "rh.aparc.DKTatlas.stats_lateralorbitofrontal_ThickAvg",
    "rh.aparc.DKTatlas.stats_medialorbitofrontal_ThickAvg",
    "rh.aparc.DKTatlas.stats_parahippocampal_ThickAvg",
    "rh.aparc.DKTatlas.stats_posteriorcingulate_ThickAvg",
    "rh.aparc.DKTatlas.stats_precuneus_ThickAvg",
    "rh.aparc.DKTatlas.stats_rostralanteriorcingulate_ThickAvg",
    "rh.aparc.DKTatlas.stats_superiorparietal_ThickAvg",
]

STAGE1_CLIN = ["age_clean", "sex_male", "severity", "olf_imp_ini", "olfaction"]
STAGE2_CLIN = ["age_clean", "sex_male", "olf_imp_ini", "olfaction", "gds", "weimus_g"]


def parse_age_clean(val) -> float:
    """Parse 5-year age bins to midpoints and fix Excel drag-fill ('30-35'..'30-58' -> 32.0)."""
    parts = [float(p) for p in str(val).strip().replace(">", "").split("-") if p.strip()]
    if len(parts) == 2:
        lo, hi = parts
        return 32.0 if (lo == 30.0 and hi > 34.0) else 0.5 * (lo + hi)
    return parts[0] if parts else np.nan


def load_post_covid() -> pd.DataFrame:
    if not DATA.exists():
        DATA.parent.mkdir(parents=True, exist_ok=True)
        print("Downloading public dataset from Zenodo mirror...")
        urllib.request.urlretrieve(URL, DATA)
    df = pd.read_excel(DATA, sheet_name="Combined")
    df["group"] = df["group"].astype(str).str.strip().str.upper()
    df = df[df["group"].isin(["PCC", "UPC"])].copy()
    df["age_clean"] = df["age"].map(parse_age_clean)
    df["sex_male"] = (df["sex"].astype(str).str.strip().str.lower() == "male").astype(float)
    return df


def make_model(c_val: float = 0.04, balanced: bool = True):
    return make_pipeline(
        SimpleImputer(strategy="median"),
        StandardScaler(),
        LogisticRegression(
            C=c_val,
            class_weight="balanced" if balanced else None,
            max_iter=2000,
        ),
    )


def eval_repeated_cv(X: pd.DataFrame, y: np.ndarray, c_val: float, balanced: bool = True):
    cv = RepeatedStratifiedKFold(n_splits=5, n_repeats=10, random_state=2026)
    aucs, bal_accs = [], []
    Xv = X.values.astype(float)
    for tr, te in cv.split(Xv, y):
        clf = make_model(c_val=c_val, balanced=balanced)
        clf.fit(Xv[tr], y[tr])
        prob = clf.predict_proba(Xv[te])[:, 1]
        aucs.append(roc_auc_score(y[te], prob))
        bal_accs.append(balanced_accuracy_score(y[te], (prob >= 0.5).astype(int)))
    return float(np.mean(aucs)), float(np.std(aucs)), float(np.mean(bal_accs))


def build_directional_samples(X: pd.DataFrame, fitted_pipeline) -> pd.DataFrame:
    """Build 3 interpretable patient profiles: Cohort Median, Resilient (-0.30 SD risk), Vulnerable (+0.30 SD risk)."""
    mu = X.median()
    sd = X.std().replace(0, 1.0)
    coefs = fitted_pipeline.named_steps["logisticregression"].coef_[0]
    signs = np.sign(coefs)
    low_risk = mu - 0.30 * signs * sd
    high_risk = mu + 0.30 * signs * sd
    for bcol in ["sex_male", "olf_imp_ini"]:
        if bcol in X.columns:
            low_risk[bcol] = 0.0 if signs[list(X.columns).index(bcol)] >= 0 else 1.0
            high_risk[bcol] = 1.0 if signs[list(X.columns).index(bcol)] >= 0 else 0.0
    return pd.DataFrame(
        [mu, low_risk, high_risk],
        columns=X.columns,
        index=[
            "Profile A: Cohort median baseline",
            "Profile B: Resilient profile (-0.30 SD risk)",
            "Profile C: Vulnerable profile (+0.30 SD risk)",
        ],
    )


def main() -> None:
    df = load_post_covid()
    Path("models").mkdir(exist_ok=True)

    # ---------------- STAGE 1: Early Diagnosis / Syndrome Identification ----------------
    y_s1 = (df["group"] == "PCC").astype(int).values
    s1_mri_cols = DMI_FEATURES
    s1_multi_cols = DMI_FEATURES + STAGE1_CLIN

    print(f"=== STAGE 1: Post-COVID Syndrome Identification (n={len(y_s1)}: {y_s1.sum()} PCC vs {len(y_s1)-y_s1.sum()} UPC) ===")
    auc_s1_mri, sd_s1_mri, ba_s1_mri = eval_repeated_cv(df[s1_mri_cols], y_s1, c_val=0.5, balanced=True)
    auc_s1_mul, sd_s1_mul, ba_s1_mul = eval_repeated_cv(df[s1_multi_cols], y_s1, c_val=0.2, balanced=True)
    print(f"  Pure Brain MRI (6 DMI features)                 -> ROC-AUC: {auc_s1_mri:.3f} +/- {sd_s1_mri:.3f} | Bal. Acc: {ba_s1_mri:.3f}")
    print(f"  MRI + Age/Sex/Severity/Objective Olfaction      -> ROC-AUC: {auc_s1_mul:.3f} +/- {sd_s1_mul:.3f} | Bal. Acc: {ba_s1_mul:.3f}")

    s1_mri_model = make_model(c_val=0.5, balanced=True).fit(df[s1_mri_cols], y_s1)
    s1_mul_model = make_model(c_val=0.2, balanced=True).fit(df[s1_multi_cols], y_s1)
    joblib.dump(s1_mri_model, "models/stage1_mri_diagnosis.joblib")
    joblib.dump(s1_mul_model, "models/stage1_multimodal_diagnosis.joblib")

    # ---------------- STAGE 2: Cognitive Impairment Screening (MoCA < 26) ---------------
    pcc88 = df[(df["group"] == "PCC") & df["moca"].notna()]
    y_88 = (pcc88["moca"] < 26).astype(int).values
    cog126 = df[df["moca"].notna()]
    y_126 = (cog126["moca"] < 26).astype(int).values

    s2_mri_cols = DMI_FEATURES + LIT_ROIS
    s2_multi_cols = DMI_FEATURES + LIT_ROIS + STAGE2_CLIN

    print(f"\n=== STAGE 2: Cognitive Impairment Screening (MoCA < 26; full post-COVID n={len(y_126)}, {y_126.sum()} impaired) ===")
    a0, s0, b0 = eval_repeated_cv(pcc88[DMI_FEATURES], y_88, c_val=1.0, balanced=False)
    a1, s1, b1 = eval_repeated_cv(cog126[DMI_FEATURES], y_126, c_val=0.2, balanced=True)
    a2, s2, b2 = eval_repeated_cv(cog126[s2_mri_cols], y_126, c_val=0.04, balanced=True)
    a3, s3, b3 = eval_repeated_cv(cog126[s2_multi_cols], y_126, c_val=0.04, balanced=True)

    print(f"  1. Naive Baseline (6 global DMI, PCC-only n=88) -> ROC-AUC: {a0:.3f} +/- {s0:.3f} | Bal. Acc: {b0:.3f}")
    print(f"  2. Full Post-COVID Cohort (6 DMI, n=126)        -> ROC-AUC: {a1:.3f} +/- {s1:.3f} | Bal. Acc: {b1:.3f}")
    print(f"  3. Regional + Microstructural MRI (30 MRI cols) -> ROC-AUC: {a2:.3f} +/- {s2:.3f} | Bal. Acc: {b2:.3f}")
    print(f"  4. Multimodal MRI + Non-Cog Clinical (36 cols)  -> ROC-AUC: {a3:.3f} +/- {s3:.3f} | Bal. Acc: {b3:.3f}")

    s2_mri_model = make_model(c_val=0.04, balanced=True).fit(cog126[s2_mri_cols], y_126)
    s2_mul_model = make_model(c_val=0.04, balanced=True).fit(cog126[s2_multi_cols], y_126)
    joblib.dump(s2_mri_model, "models/screening_mri_model.joblib")
    joblib.dump(s2_mul_model, "models/screening_model.joblib")

    # ---------------- Sample Patient Predictions (Stage 1 & Stage 2) --------------------
    s1_samples = build_directional_samples(df[s1_multi_cols], s1_mul_model)
    s2_samples = build_directional_samples(cog126[s2_multi_cols], s2_mul_model)

    summary = pd.DataFrame(index=s2_samples.index)
    summary["Stage1_PCC_prob"] = s1_mul_model.predict_proba(s1_samples)[:, 1].round(3)
    summary["Stage2_MoCA<26_risk"] = s2_mul_model.predict_proba(s2_samples)[:, 1].round(3)
    summary["Cognitive_flag"] = np.where(summary["Stage2_MoCA<26_risk"] >= 0.5, "screen-positive", "screen-negative")

    print("\n=== Sample Two-Stage Predictions ===")
    print(summary.to_string())
    print("\nExploratory research pipeline (5-fold x 10 repeated CV). External longitudinal validation required before clinical use.")


if __name__ == "__main__":
    main()
