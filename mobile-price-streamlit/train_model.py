"""Train the mobile price model.

Data decisions (see README for the reasoning):
  * data/raw/mobile_price_cleaned.csv  -> used to train the spec -> price model.
      - exact duplicates removed
      - Mobile_Size >= 8 (typos such as 44.0) and RAM == 0 removed
      - Price < 4000 removed: those rows are on a different price scale (older / USD-like
        listings, e.g. 6 GB RAM @ 649) and make the target inconsistent.
  * data/raw/mobile_catalog_brands.xlsx -> brand statistics + brand price multiplier.
      Its prices show no relationship with specs (CV R2 < 0), so it is NOT used to fit the model.
"""
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.model_selection import KFold, cross_val_predict, train_test_split
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).parent
RAW, PROC, MODELS = ROOT / "data/raw", ROOT / "data/processed", ROOT / "models"
FEATURES = ["RAM", "ROM", "Mobile_Size", "Primary_Cam", "Selfi_Cam", "Battery_Power"]


def load_training_data():
    df = pd.read_csv(RAW / "mobile_price_cleaned.csv")
    n0 = len(df)
    df = df.drop_duplicates()
    n_dup = n0 - len(df)
    df = df[(df.Mobile_Size < 8) & (df.RAM > 0)]
    n_out = n0 - n_dup - len(df)
    df = df[df.Price >= 4000]
    print(f"cleaned csv: {n0} rows -> {len(df)} (dups {n_dup}, outliers {n_out}, price-scale {n0-n_dup-n_out-len(df)})")
    return df.reset_index(drop=True)


def load_catalog():
    cat = pd.read_excel(RAW / "mobile_catalog_brands.xlsx").rename(columns={"Brand me": "Brand"})
    return cat.drop_duplicates().reset_index(drop=True)


def main():
    df = load_training_data()
    cat = load_catalog()
    X, y = df[FEATURES], np.log(df.Price)  # log target: prices are right-skewed

    candidates = {
        "Ridge": make_pipeline(StandardScaler(), Ridge(alpha=1.0)),
        "RandomForest": RandomForestRegressor(300, min_samples_leaf=2, random_state=42, n_jobs=-1),
        "GradientBoosting": GradientBoostingRegressor(n_estimators=250, max_depth=3, learning_rate=0.05,
                                                      subsample=0.8, random_state=42),
    }
    cv = KFold(5, shuffle=True, random_state=42)
    scores = {}
    for name, m in candidates.items():
        p = np.exp(cross_val_predict(m, X, y, cv=cv))
        scores[name] = {"cv_r2": round(r2_score(df.Price, p), 4),
                        "cv_mae": round(mean_absolute_error(df.Price, p), 0)}
        print(f"{name:18s} CV R2={scores[name]['cv_r2']:.3f}  MAE=Rs{scores[name]['cv_mae']:,.0f}")
    best = max(scores, key=lambda k: scores[k]["cv_r2"])
    print("best:", best)

    # hold-out check for the chosen model, then refit on all data
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, random_state=7)
    holdout = candidates[best].fit(Xtr, ytr)
    hp = np.exp(holdout.predict(Xte))
    holdout_r2 = r2_score(np.exp(yte), hp)
    model = candidates[best].fit(X, y)

    # residual spread (log scale) -> +/- band shown to the user
    resid = y - cross_val_predict(candidates[best], X, y, cv=cv)
    band = float(np.quantile(np.abs(resid), 0.68))

    # brand multiplier from catalog (relative to overall mean; ~0.97-1.04, documented as weak)
    brand_mean = cat.groupby("Brand").Price.mean()
    brand_mult = (brand_mean / cat.Price.mean()).round(4).to_dict()

    imp = {}
    if hasattr(model, "feature_importances_"):
        imp = dict(zip(FEATURES, model.feature_importances_.round(4).tolist()))

    joblib.dump({"model": model, "features": FEATURES, "band": band, "brand_mult": brand_mult,
                 "train_ranges": {f: [float(X[f].min()), float(X[f].max())] for f in FEATURES},
                 "defaults": {"Selfi_Cam": float(X.Selfi_Cam.median())}}, MODELS / "price_model.joblib")
    metrics = {"best_model": best, "candidates": scores, "holdout_r2": round(holdout_r2, 4),
               "train_rows": len(df), "band_log": round(band, 4), "feature_importance": imp,
               "catalog_cv_note": "Catalog (xlsx) specs vs price: 5-fold CV R2 < 0, so it is used for brand statistics only."}
    (MODELS / "metrics.json").write_text(json.dumps(metrics, indent=2))
    df.to_csv(PROC / "training_data.csv", index=False)
    cat.to_csv(PROC / "catalog.csv", index=False)
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
