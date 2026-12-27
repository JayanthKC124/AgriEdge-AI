"""
Train the LightGBM crop-yield regressor.

Usage:
    python tabular/train_lgbm.py                    # uses data/yield_data.csv
    python tabular/train_lgbm.py --csv my_data.csv  # your own CSV (same columns)

Outputs (in models/):
    yield_lgbm.txt     LightGBM booster (fully offline, no pickle)
    yield_meta.json    feature order, crop codes + ideal conditions, metrics
"""
import argparse
import json
from pathlib import Path

import lightgbm as lgb
import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split

import make_dataset as md

ROOT = Path(__file__).resolve().parents[1]
FEATURES = ["crop_code", "N", "P", "K", "pH", "rainfall", "temperature", "humidity"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default=str(ROOT / "data" / "yield_data.csv"))
    ap.add_argument("--real", action="store_true",
                    help="mark the CSV as real field data (otherwise the dashboard says 'synthetic data')")
    args = ap.parse_args()

    csv = Path(args.csv)
    if not csv.exists():
        print("No dataset found -> generating synthetic data first.")
        csv.parent.mkdir(exist_ok=True)
        md.generate().round(3).to_csv(csv, index=False)

    df = pd.read_csv(csv)
    missing = set(md.COLUMNS) - set(df.columns)
    if missing:
        raise SystemExit(f"CSV is missing columns: {missing}")

    crops = sorted(df["crop"].unique())
    code = {c: i for i, c in enumerate(crops)}
    df["crop_code"] = df["crop"].map(code)

    X = df[FEATURES]
    y = df["yield_q_per_acre"]
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)

    model = lgb.LGBMRegressor(
        n_estimators=1200, learning_rate=0.05, num_leaves=48,
        min_child_samples=20, subsample=0.9, subsample_freq=1,
        colsample_bytree=0.9, random_state=42, verbose=-1,
    )
    model.fit(
        X_tr, y_tr, eval_set=[(X_te, y_te)], eval_metric="rmse",
        categorical_feature=["crop_code"],
        callbacks=[lgb.early_stopping(50, verbose=False)],
    )

    pred = model.predict(X_te)
    rmse = float(np.sqrt(mean_squared_error(y_te, pred)))
    mae = float(mean_absolute_error(y_te, pred))
    r2 = float(r2_score(y_te, pred))
    # relative error is more meaningful because crops have very different scales
    mape = float(np.mean(np.abs(pred - y_te) / np.maximum(y_te, 1e-6)) * 100)
    print(f"RMSE={rmse:.2f}  MAE={mae:.2f}  R2={r2:.4f}  MAPE={mape:.1f}%  (test rows={len(y_te)})")

    out = ROOT / "models"
    out.mkdir(exist_ok=True)
    model.booster_.save_model(str(out / "yield_lgbm.txt"))

    # typical relative error per crop on the held-out test set -> used for the "likely range" in the UI
    ape = np.abs(pred - y_te.values) / np.maximum(y_te.values, 1e-6)
    rel_err = {c: float(np.median(ape[(X_te["crop_code"] == code[c]).values])) for c in crops}

    profiles = {}
    for c in crops:
        info = md.CROPS.get(c)
        sub = df[df["crop"] == c]
        entry = {
            "code": code[c],
            "typical_yield": round(float(sub["yield_q_per_acre"].quantile(0.9)), 1),
            "rel_err": round(min(max(rel_err[c] * 1.5, 0.05), 0.4), 3),
        }
        if info:
            n, p, k, ph, rain, t = info["opt"]
            entry["ideal"] = dict(N=n, P=p, K=k, pH=ph, rainfall=rain, temperature=t)
        profiles[c] = entry

    meta = {
        "features": FEATURES,
        "unit": "quintal per acre",
        "crops": profiles,
        "metrics": {"rmse": round(rmse, 3), "mae": round(mae, 3), "r2": round(r2, 4),
                    "mape_percent": round(mape, 2), "test_rows": int(len(y_te))},
        "importance": {f: int(v) for f, v in zip(FEATURES, model.booster_.feature_importance("gain"))},
        "data_source": str(csv.name),
        "synthetic": not args.real,
    }
    (out / "yield_meta.json").write_text(json.dumps(meta, indent=2))
    print("Saved models/yield_lgbm.txt and models/yield_meta.json")


if __name__ == "__main__":
    main()
