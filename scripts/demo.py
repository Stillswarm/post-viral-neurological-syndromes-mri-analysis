#!/usr/bin/env python3
"""Demo: train the small MRI screening model and predict on sample inputs.

Works locally or on Google Colab. Downloads the public dataset if missing.
DEMONSTRATION ONLY - not a clinical tool.
"""
import urllib.request
import warnings

warnings.filterwarnings("ignore", category=FutureWarning)
from pathlib import Path

import joblib
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score, StratifiedKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

URL = "https://zenodo.org/records/10823138/files/Dryad_final.xlsx"
DATA = Path("data/raw/Dryad_final.xlsx")
FEATURES = ["total_gm_extra", "total_gm_csf", "total_gm_intra",
            "total_wm_extra", "total_wm_csf", "total_wm_intra"]


def load():
    if not DATA.exists():
        DATA.parent.mkdir(parents=True, exist_ok=True)
        print("Downloading dataset...")
        urllib.request.urlretrieve(URL, DATA)
    df = pd.read_excel(DATA, sheet_name="Combined")
    df = df[(df["group"].astype(str).str.upper() == "PCC") & df["moca"].notna()]
    return df[FEATURES], (df["moca"] < 26).astype(int)  # 1 = MoCA<26 (screen-positive)


def main():
    X, y = load()
    print(f"Training on {len(y)} post-COVID records ({y.sum()} with MoCA<26)")
    model = make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=2000))
    cv = StratifiedKFold(5, shuffle=True, random_state=2026)
    auc = cross_val_score(model, X, y, cv=cv, scoring="roc_auc")
    print(f"5-fold ROC-AUC: {auc.mean():.2f} +/- {auc.std():.2f}  (0.5 = chance)")
    model.fit(X, y)
    Path("models").mkdir(exist_ok=True)
    joblib.dump(model, "models/screening_model.joblib")

    # Sample inputs: cohort average, and +/-1.5 SD shifts of every feature.
    mu, sd = X.mean(), X.std()
    samples = pd.DataFrame(
        [mu, mu - 1.5 * sd, mu + 1.5 * sd], columns=FEATURES,
        index=["Sample A: cohort average", "Sample B: all measures -1.5 SD",
               "Sample C: all measures +1.5 SD"])
    samples["risk_of_MoCA<26"] = model.predict_proba(samples[FEATURES])[:, 1].round(3)
    samples["flag"] = (samples["risk_of_MoCA<26"] >= 0.5).map({True: "screen-positive", False: "screen-negative"})
    print("\nPredictions on sample inputs:")
    print(samples[["risk_of_MoCA<26", "flag"]].to_string())
    print("\nDemonstration only. Model performance is near chance; not for clinical use.")


if __name__ == "__main__":
    main()
