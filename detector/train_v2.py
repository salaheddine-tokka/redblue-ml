"""detector/train_v2.py - v2: features fenêtrées + seuil calibré sur l'évasion."""
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

FEATURES_V1 = [
    "cpu_percent", "io_read_bytes", "io_write_bytes",
    "files_created", "net_connections", "distinct_remote_ports",
]
FEATURES_V2 = ["files_created", "files_roll10", "net_connections", "distinct_remote_ports"]
WINDOW = 10                    # secondes
CAL_RATES = [20.0, 2.0, 0.5]   # rythmes utilisés pour calibrer le seuil
MAX_FPR = 0.10                 # fausses alertes tolérées sur le normal
MODEL_PATH = Path("models/model_v2.joblib")
RUN = 72                       # 2 runs normaux = 72 lignes


def add_window(df):
    """Ajoute files_roll10: moyenne glissante de files_created, calculée run par run."""
    df = df.copy()
    run_id = (df["timestamp"].diff() > 3).cumsum()  # un trou > 3s = nouveau run
    df["files_roll10"] = df.groupby(run_id)["files_created"].transform(
        lambda s: s.rolling(WINDOW, min_periods=1).mean()
    )
    return df


normal = add_window(pd.read_csv("data/normal.csv"))
extra = add_window(pd.read_csv("data/normal_extra.csv"))
suspect = add_window(pd.read_csv("data/suspect.csv"))
evasion = add_window(pd.read_csv("data/evasion.csv"))
v1 = joblib.load("models/model_v1.joblib")

split = int(len(normal) * 0.8)
holdout = normal.iloc[split:]

train = pd.concat([normal.iloc[:split], extra.iloc[:RUN]], ignore_index=True)
cal_norm = pd.concat([holdout, extra.iloc[RUN:2 * RUN]], ignore_index=True)
eval_norm = extra.iloc[2 * RUN:]
cal_evasion = evasion[evasion["rate"].isin(CAL_RATES)]
print(f"train: {len(train)} | calibration: {len(cal_norm)} normales + {len(cal_evasion)} évasion "
      f"| test normal: {len(eval_norm)}\n")

model = make_pipeline(
    StandardScaler(),
    IsolationForest(n_estimators=300, random_state=42),
)
model.fit(train[FEATURES_V2])


def scores(df):
    return model.decision_function(df[FEATURES_V2])


s_norm, s_evas = scores(cal_norm), scores(cal_evasion)
best = (0.0, 0.0, 0.0)
for thr in np.unique(np.concatenate([s_norm, s_evas])):
    fpr = (s_norm <= thr).mean()
    tpr = (s_evas <= thr).mean()
    if fpr <= MAX_FPR and tpr > best[1]:
        best = (float(thr), tpr, fpr)
thr = best[0]
print(f"Seuil v2 = {thr:.4f} (v1 = 0.0000)")
print(f"Calibration: détection évasion {best[1]:.3f}, fausses alertes {best[2]:.3f}\n")


def det(df):
    d1 = (v1.predict(df[FEATURES_V1]) == -1).mean()
    d2 = (scores(df) <= thr).mean()
    return d1, d2


print("Détection par rythme d'évasion:")
for rate, g in evasion.groupby("rate"):
    d1, d2 = det(g)
    tag = "calibration" if rate in CAL_RATES else "TEST (jamais vu)"
    print(f"  {rate:4.1f} fichiers/s   v1={d1:.3f}   v2={d2:.3f}   [{tag}]")

test_ev = evasion[~evasion["rate"].isin(CAL_RATES)]
d1, d2 = det(test_ev)
print(f"\nÉvasion de TEST (5, 1, 0.3/s): v1={d1:.3f}  v2={d2:.3f}")

for name in ("burst", "scan"):
    d1, d2 = det(suspect[suspect["label"] == name])
    print(f"Détection {name:5s}: v1={d1:.3f}  v2={d2:.3f}")

d1, d2 = det(eval_norm)
print(f"Fausses alertes (normal de test): v1={d1:.3f}  v2={d2:.3f}")

MODEL_PATH.parent.mkdir(exist_ok=True)
joblib.dump(
    {"model": model, "threshold": thr, "features": FEATURES_V2, "window": WINDOW},
    MODEL_PATH,
)
print(f"\nModèle sauvegardé: {MODEL_PATH}")