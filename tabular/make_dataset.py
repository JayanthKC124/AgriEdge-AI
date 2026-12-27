"""
Generate a SYNTHETIC crop-yield dataset (data/yield_data.csv).

IMPORTANT (be honest in your report/viva):
    This data is generated from simple agronomic "response curves"
    (yield drops when N-P-K, pH, rainfall or temperature move away from the
    crop's optimum) plus random noise. It is NOT field data.
    It exists so the pipeline works end-to-end with no internet.
    To use real data, replace data/yield_data.csv with a CSV that has the same
    columns (see COLUMNS below) and re-run tabular/train_lgbm.py.

Run:
    python tabular/make_dataset.py
"""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

# crop: base yield (quintal / acre) at ideal conditions + ideal values
# opt = (N kg/ha, P kg/ha, K kg/ha, pH, rainfall mm/season, temperature C)
CROPS = {
    "Rice":      dict(base=24,  opt=(100, 50, 45, 6.0, 1200, 27)),
    "Wheat":     dict(base=18,  opt=(110, 55, 40, 6.5, 600, 20)),
    "Maize":     dict(base=26,  opt=(120, 55, 45, 6.3, 700, 25)),
    "Ragi":      dict(base=10,  opt=(55, 30, 25, 6.2, 600, 26)),
    "Jowar":     dict(base=9,   opt=(70, 35, 30, 6.8, 550, 28)),
    "Cotton":    dict(base=8,   opt=(90, 45, 45, 6.8, 800, 28)),
    "Sugarcane": dict(base=400, opt=(130, 60, 60, 7.0, 1500, 28)),
    "Tomato":    dict(base=100, opt=(110, 65, 80, 6.3, 700, 24)),
    "Potato":    dict(base=80,  opt=(120, 60, 100, 5.8, 600, 18)),
}

COLUMNS = ["crop", "N", "P", "K", "pH", "rainfall", "temperature", "humidity", "yield_q_per_acre"]


def response(x, opt, width):
    """Smooth bell-shaped response in (0.05 .. 1]."""
    return 0.05 + 0.95 * np.exp(-((x - opt) / width) ** 2)


def generate(n_per_crop: int = 900, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    rows = []
    for crop, info in CROPS.items():
        n_o, p_o, k_o, ph_o, r_o, t_o = info["opt"]
        # Farmers' fields cluster around sensible values, so sample around the
        # optimum with realistic spread (a few extreme cases still occur).
        N = np.clip(rng.normal(n_o, 0.35 * n_o, n_per_crop), 0.1 * n_o, 2.2 * n_o)
        P = np.clip(rng.normal(p_o, 0.35 * p_o, n_per_crop), 0.1 * p_o, 2.2 * p_o)
        K = np.clip(rng.normal(k_o, 0.35 * k_o, n_per_crop), 0.1 * k_o, 2.2 * k_o)
        pH = np.clip(rng.normal(ph_o, 0.8, n_per_crop), 4.3, 9.0)
        rain = np.clip(rng.normal(r_o, 0.3 * r_o, n_per_crop), 0.2 * r_o, 2.2 * r_o)
        temp = rng.normal(t_o, 4.0, n_per_crop)
        hum = rng.uniform(35, 95, n_per_crop)

        f = (
            response(N, n_o, 1.1 * n_o)
            * response(P, p_o, 1.1 * p_o)
            * response(K, k_o, 1.1 * k_o)
            * response(pH, ph_o, 1.6)
            * response(rain, r_o, 0.9 * r_o)
            * response(temp, t_o, 9.0)
            * (0.9 + 0.1 * (hum / 95))
        )
        noise = rng.normal(1.0, 0.05, n_per_crop)
        y = info["base"] * f * noise
        df = pd.DataFrame(
            dict(crop=crop, N=N, P=P, K=K, pH=pH, rainfall=rain,
                 temperature=temp, humidity=hum, yield_q_per_acre=np.clip(y, 0.1, None))
        )
        rows.append(df)
    return pd.concat(rows, ignore_index=True).sample(frac=1, random_state=seed).reset_index(drop=True)


if __name__ == "__main__":
    out = ROOT / "data" / "yield_data.csv"
    out.parent.mkdir(exist_ok=True)
    df = generate()
    df.round(3).to_csv(out, index=False)
    print(f"Wrote {len(df)} rows -> {out}")
    print(df.groupby("crop")["yield_q_per_acre"].describe().round(1))
