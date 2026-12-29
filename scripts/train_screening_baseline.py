#!/usr/bin/env python3
"""Run repeated-CV evaluation for Two-Stage Post-COVID MRI Diagnosis and Cognitive Screening.

Stage 1 (Early Diagnosis / Syndrome Identification, n=127 post-COVID participants):
  Classify Post-COVID Condition (PCC, n=89) vs Unimpaired Post-COVID (UPC, n=38)
  using objective brain MRI microstructure (DMI) and non-circular clinical/olfactory markers.

Stage 2 (Cognitive Outcome / Impairment Screening, MoCA < 26):
  Ablation from the initial PCC-only 6-DMI pilot (n=88) to the full MoCA-labeled
  post-COVID cohort (PCC + UPC, n=126; 43 MoCA<26, 83 MoCA>=26), incorporating:
    - Clean numeric parsing of the workbook's 5-year age bins (fixing Excel drag-fill strings)
    - 24 literature-prespecified limbic & frontoparietal/DMN FreeSurfer ROIs
      (Douaud et al., Nature 2022; Seo et al., Nature Communications 2025)
    - Non-cognitive clinical markers (age, sex, olfaction, mood/GDS, fatigue/WEIMuS)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import warnings
from pathlib import Path

warnings.filterwarnings("ignore", category=FutureWarning)
from statistics import mean, pstdev
from typing import Any

import numpy as np
from openpyxl import load_workbook
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    balanced_accuracy_score,
    brier_score_loss,
    confusion_matrix,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import RepeatedStratifiedKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


DMI_FEATURES = [
    "total_gm_extra",
    "total_gm_csf",
    "total_gm_intra",
    "total_wm_extra",
    "total_wm_csf",
    "total_wm_intra",
]

# Literature-prespecified COVID-19 cognitive/limbic regions (Douaud et al., Nature 2022;
# Seo et al., Nat. Commun. 2025): bilateral orbitofrontal, parahippocampal, entorhinal,
# insula, anterior/posterior/isthmus cingulate, precuneus, superior/inferior parietal
# cortical thickness (DKT atlas) plus bilateral hippocampal volume (aseg).
LITERATURE_ROI_FEATURES = [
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

# Non-circular objective/acute features for Stage 1 syndrome identification
STAGE1_CLINICAL_FEATURES = [
    "age_clean",
    "sex_male",
    "severity",
    "olf_imp_ini",
    "olfaction",
]

# Non-cognitive clinical/symptom features for Stage 2 MoCA<26 screening (excludes MoCA & cognitive flags)
STAGE2_CLINICAL_FEATURES = [
    "age_clean",
    "sex_male",
    "olf_imp_ini",
    "olfaction",
    "gds",
    "weimus_g",
]


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def parse_age_clean(raw: Any) -> float:
    """Convert 5-year age-bin strings to numeric midpoints, correcting Excel drag-fill on '30-34'."""
    if raw is None:
        return float("nan")
    text = str(raw).strip()
    if not text:
        return float("nan")
    parts = [float(p) for p in text.replace(">", "").split("-") if p.strip()]
    if len(parts) == 2:
        low, high = parts
        # In Dryad_final.xlsx, '30-34' was drag-filled in Excel to '30-35'..'30-58'.
        if low == 30.0 and high > 34.0:
            return 32.0
        return 0.5 * (low + high)
    return parts[0] if parts else float("nan")


def _to_float(val: Any) -> float:
    if val is None or (isinstance(val, str) and not val.strip()):
        return float("nan")
    try:
        return float(val)
    except (TypeError, ValueError):
        return float("nan")


def load_post_covid_records(path: Path) -> list[dict[str, Any]]:
    workbook = load_workbook(path, read_only=True, data_only=True)
    if "Combined" not in workbook.sheetnames:
        workbook.close()
        raise ValueError("Workbook is missing the Combined sheet")
    sheet = workbook["Combined"]
    rows = sheet.iter_rows(values_only=True)
    headers = [str(value).strip() if value is not None else "" for value in next(rows)]
    idx = {name: i for i, name in enumerate(headers)}

    needed = [
        "group", "moca", "age", "sex", "severity", "olf_imp_ini", "olfaction",
        "gds", "weimus_g", *DMI_FEATURES, *LITERATURE_ROI_FEATURES,
    ]
    missing = [col for col in needed if col not in idx]
    if missing:
        workbook.close()
        raise ValueError(f"Missing required columns: {missing}")

    records: list[dict[str, Any]] = []
    for row in rows:
        group = str(row[idx["group"]] or "").strip().upper()
        if group not in {"PCC", "UPC"}:
            continue
        rec: dict[str, Any] = {
            "group": group,
            "age_raw": str(row[idx["age"]] or "").strip(),
            "sex_raw": str(row[idx["sex"]] or "").strip(),
            "age_clean": parse_age_clean(row[idx["age"]]),
            "sex_male": 1.0 if str(row[idx["sex"]] or "").strip().lower() == "male" else 0.0,
            "moca": _to_float(row[idx["moca"]]),
        }
        for col in ["severity", "olf_imp_ini", "olfaction", "gds", "weimus_g", *DMI_FEATURES, *LITERATURE_ROI_FEATURES]:
            rec[col] = _to_float(row[idx[col]])
        records.append(rec)
    workbook.close()
    return records


def build_dataset(path: Path, cohort: str = "all_post_covid") -> tuple[np.ndarray, np.ndarray, list[str]]:
    """Build Stage 2 MoCA<26 dataset for compatibility with threshold/calibration scripts."""
    records = load_post_covid_records(path)
    if cohort == "pcc_only":
        filtered = [r for r in records if r["group"] == "PCC" and not np.isnan(r["moca"])]
    else:
        filtered = [r for r in records if not np.isnan(r["moca"])]
    feature_names = [*DMI_FEATURES, *LITERATURE_ROI_FEATURES, *STAGE2_CLINICAL_FEATURES]
    x = np.asarray([[r[name] for name in feature_names] for r in filtered], dtype=float)
    y = np.asarray([int(r["moca"] < 26.0) for r in filtered], dtype=int)
    return x, y, feature_names


def make_numeric_pipeline(c_value: float = 1.0, balanced: bool = True) -> Pipeline:
    return Pipeline([
        ("impute", SimpleImputer(strategy="median")),
        ("scale", StandardScaler()),
        ("model", LogisticRegression(
            C=c_value,
            class_weight="balanced" if balanced else None,
            solver="lbfgs",
            max_iter=2000,
        )),
    ])


def fold_metrics(y_true: np.ndarray, probabilities: np.ndarray) -> dict[str, float]:
    predictions = (probabilities >= 0.5).astype(int)
    tn, fp, fn, tp = confusion_matrix(y_true, predictions, labels=[0, 1]).ravel()
    return {
        "roc_auc": float(roc_auc_score(y_true, probabilities)),
        "balanced_accuracy": float(balanced_accuracy_score(y_true, predictions)),
        "sensitivity": float(recall_score(y_true, predictions, zero_division=0)),
        "specificity": float(tn / (tn + fp)) if tn + fp else 0.0,
        "brier_score": float(brier_score_loss(y_true, probabilities)),
    }


def evaluate_models(
    x_dict: dict[str, tuple[np.ndarray, np.ndarray, Any]],
    n_splits: int,
    n_repeats: int,
    seed: int,
) -> dict[str, Any]:
    results: dict[str, Any] = {}
    for name, (x, y, estimator_factory) in x_dict.items():
        splitter = RepeatedStratifiedKFold(n_splits=n_splits, n_repeats=n_repeats, random_state=seed)
        fold_rows = []
        for train_idx, test_idx in splitter.split(x, y):
            clf = estimator_factory()
            clf.fit(x[train_idx], y[train_idx])
            probs = clf.predict_proba(x[test_idx])[:, 1]
            fold_rows.append(fold_metrics(y[test_idx], probs))
        results[name] = {
            "n": int(len(y)),
            "positive": int(y.sum()),
            "negative": int((y == 0).sum()),
            "metrics": {
                m: {
                    "mean": round(mean(r[m] for r in fold_rows), 4),
                    "sd_across_folds": round(pstdev(r[m] for r in fold_rows), 4),
                }
                for m in fold_rows[0].keys()
            },
        }
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", type=Path, nargs="?", default=Path("data/raw/Dryad_final.xlsx"))
    parser.add_argument("--splits", type=int, default=5)
    parser.add_argument("--repeats", type=int, default=10)
    parser.add_argument("--seed", type=int, default=2026)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("reports/generated/screening_baseline.json"),
    )
    args = parser.parse_args()
    if not args.workbook.is_file():
        parser.error(f"Workbook not found: {args.workbook}")

    records = load_post_covid_records(args.workbook)

    # Stage 1: PCC (89) vs UPC (38), n = 127
    y_s1 = np.asarray([int(r["group"] == "PCC") for r in records], dtype=int)
    x_s1_dmi = np.asarray([[r[c] for c in DMI_FEATURES] for r in records], dtype=float)
    x_s1_multi = np.asarray([[r[c] for c in [*DMI_FEATURES, *STAGE1_CLINICAL_FEATURES]] for r in records], dtype=float)

    stage1_specs = {
        "majority_baseline": (x_s1_dmi, y_s1, lambda: DummyClassifier(strategy="prior")),
        "dmi_6_mri_only": (x_s1_dmi, y_s1, lambda: make_numeric_pipeline(c_value=0.5, balanced=True)),
        "dmi_plus_objective_clinical": (x_s1_multi, y_s1, lambda: make_numeric_pipeline(c_value=0.2, balanced=True)),
    }

    # Stage 2A: Legacy PCC-only n=88 baseline (including demonstration of the raw age one-hot issue vs clean age)
    pcc_moca = [r for r in records if r["group"] == "PCC" and not np.isnan(r["moca"])]
    y_pcc88 = np.asarray([int(r["moca"] < 26.0) for r in pcc_moca], dtype=int)
    x_pcc88_dmi = np.asarray([[r[c] for c in DMI_FEATURES] for r in pcc_moca], dtype=float)
    x_pcc88_raw_demo = np.asarray([[r["age_raw"], r["sex_raw"], *[r[c] for c in DMI_FEATURES]] for r in pcc_moca], dtype=object)

    def _legacy_raw_age_pipe() -> Pipeline:
        pre = ColumnTransformer([
            ("dmi", Pipeline([("imp", SimpleImputer(strategy="median")), ("sc", StandardScaler())]), list(range(2, 8))),
            ("demo", Pipeline([("imp", SimpleImputer(strategy="most_frequent")), ("oh", OneHotEncoder(handle_unknown="ignore"))]), [0, 1]),
        ])
        return Pipeline([("pre", pre), ("m", LogisticRegression(C=1.0, solver="liblinear", max_iter=2000))])

    # Stage 2B: Full post-COVID MoCA-labeled cohort (PCC + UPC, n=126)
    all_moca = [r for r in records if not np.isnan(r["moca"])]
    y_all126 = np.asarray([int(r["moca"] < 26.0) for r in all_moca], dtype=int)
    x_126_dmi = np.asarray([[r[c] for c in DMI_FEATURES] for r in all_moca], dtype=float)
    x_126_dmi_age = np.asarray([[r[c] for c in [*DMI_FEATURES, "age_clean", "sex_male"]] for r in all_moca], dtype=float)
    x_126_mri_rois = np.asarray([[r[c] for c in [*DMI_FEATURES, *LITERATURE_ROI_FEATURES]] for r in all_moca], dtype=float)
    x_126_multimodal = np.asarray(
        [[r[c] for c in [*DMI_FEATURES, *LITERATURE_ROI_FEATURES, *STAGE2_CLINICAL_FEATURES]] for r in all_moca],
        dtype=float,
    )

    stage2_specs = {
        "majority_baseline_126": (x_126_dmi, y_all126, lambda: DummyClassifier(strategy="prior")),
        "legacy_pcc88_dmi_unweighted": (x_pcc88_dmi, y_pcc88, lambda: make_numeric_pipeline(c_value=1.0, balanced=False)),
        "legacy_pcc88_dmi_raw_onehot_age": (x_pcc88_raw_demo, y_pcc88, _legacy_raw_age_pipe),
        "post_covid_126_dmi_only": (x_126_dmi, y_all126, lambda: make_numeric_pipeline(c_value=0.2, balanced=True)),
        "post_covid_126_dmi_clean_age_sex": (x_126_dmi_age, y_all126, lambda: make_numeric_pipeline(c_value=0.2, balanced=True)),
        "post_covid_126_mri_dmi_plus_lit_rois": (x_126_mri_rois, y_all126, lambda: make_numeric_pipeline(c_value=0.04, balanced=True)),
        "post_covid_126_multimodal_mri_clinical": (x_126_multimodal, y_all126, lambda: make_numeric_pipeline(c_value=0.04, balanced=True)),
    }

    s1_results = evaluate_models(stage1_specs, args.splits, args.repeats, args.seed)
    s2_results = evaluate_models(stage2_specs, args.splits, args.repeats, args.seed)

    report = {
        "source_doi": "10.5061/dryad.kkwh70s9g",
        "workbook_sha256": sha256(args.workbook),
        "evaluation": {
            "splitter": "RepeatedStratifiedKFold",
            "splits": args.splits,
            "repeats": args.repeats,
            "folds": args.splits * args.repeats,
            "seed": args.seed,
            "threshold": 0.5,
            "leakage_controls": [
                "Median imputation and z-score standardization fitted strictly inside each training fold.",
                "Regional MRI features prespecified from published COVID-19 neuroimaging literature (24 ROIs), not selected on this dataset.",
                "Stage 1 excludes syndrome-defining subjective complaint flags (attention, memory, fatigue, disability).",
                "Stage 2 excludes MoCA and subjective cognitive complaint flags.",
            ],
        },
        "stage1_syndrome_diagnosis": s1_results,
        "stage2_cognitive_screening": s2_results,
        "clinical_use_note": "Exploratory single-cohort research; not externally validated for clinical diagnosis.",
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n")

    print("=== Stage 1: Post-COVID Syndrome Identification (PCC vs UPC, n=127) ===")
    for k, v in s1_results.items():
        m = v["metrics"]
        print(f"  {k:36s}: AUC={m['roc_auc']['mean']:.3f}+/-{m['roc_auc']['sd_across_folds']:.3f} | "
              f"BalAcc={m['balanced_accuracy']['mean']:.3f} | Sens={m['sensitivity']['mean']:.3f} | Spec={m['specificity']['mean']:.3f}")

    print("\n=== Stage 2: Cognitive Impairment Screening (MoCA < 26) ===")
    for k, v in s2_results.items():
        m = v["metrics"]
        print(f"  {k:40s} (n={v['n']:3d}): AUC={m['roc_auc']['mean']:.3f}+/-{m['roc_auc']['sd_across_folds']:.3f} | "
              f"BalAcc={m['balanced_accuracy']['mean']:.3f} | Sens={m['sensitivity']['mean']:.3f} | Spec={m['specificity']['mean']:.3f} | "
              f"Brier={m['brier_score']['mean']:.3f}")


if __name__ == "__main__":
    main()
