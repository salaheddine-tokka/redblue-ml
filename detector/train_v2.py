"""detector/train_v2.py - Détecteur v2: réentraînement + seuil calibré sur l'évasion."""
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

FEATURES = [
    "cpu_percent", "io_read_bytes", "io_write_bytes",
    "files_created", "net_connections", "distinct_remote_ports",
]
CAL_RATES = [20.0, 2.0, 0.5]   # rythmes utilisés pour calibrer le seuil
MAX_FPR = 0.10                 # fausses alertes tolérées sur le normal
MODEL_PATH = Path("models/model_v2.joblib")

normal = pd.read_csv("data/normal.csv")
suspect = pd.read_csv("data/suspect.csv")
evasion = pd.read_csv("data/evasion.csv")
v1 = joblib.load("models/model_v1.joblib")

# Mêmes données d'entraînement que v1
split = int(len(normal) * 0.8)
train = normal.iloc[:split]
holdout = normal.iloc[split:]
cal_norm, eval_norm = holdout.iloc[::2], holdout.iloc[1::2]
cal_evasion = evasion[evasion["rate"].isin(CAL_RATES)]

model = make_pipeline(
    StandardScaler(),
    IsolationForest(n_estimators=300, random_state=42),
)
model.fit(train[FEATURES])


def scores(df):
    return model.decision_function(df[FEATURES])


# Calibration: plus haut seuil qui garde les fausses alertes <= MAX_FPR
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
    d1 = (v1.predict(df[FEATURES]) == -1).mean()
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
joblib.dump({"model": model, "threshold": thr}, MODEL_PATH)
print(f"\nModèle sauvegardé: {MODEL_PATH}")