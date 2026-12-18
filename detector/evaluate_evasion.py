"""detector/evaluate_evasion.py - Teste un modèle sur les données d'évasion."""
import argparse

import joblib
import pandas as pd

FEATURES = [
    "cpu_percent", "io_read_bytes", "io_write_bytes",
    "files_created", "net_connections", "distinct_remote_ports",
]

p = argparse.ArgumentParser()
p.add_argument("--model", default="models/model_v1.joblib")
a = p.parse_args()

model = joblib.load(a.model)
evasion = pd.read_csv("data/evasion.csv")
normal = pd.read_csv("data/normal.csv")
burst = pd.read_csv("data/suspect.csv")
burst = burst[burst["label"] == "burst"]

evasion["pred"] = (model.predict(evasion[FEATURES]) == -1).astype(int)
normal["pred"] = (model.predict(normal[FEATURES]) == -1).astype(int)
burst["pred"] = (model.predict(burst[FEATURES]) == -1).astype(int)

print(f"Modèle: {a.model}\n")
print("Taux de détection par rythme d'évasion (fichiers/s):")
print(evasion.groupby("rate")["pred"].mean().round(3).to_string())
print(f"\nDétection globale de l'évasion : {evasion['pred'].mean():.3f}")
print(f"Détection du burst d'origine   : {burst['pred'].mean():.3f}")
print(f"Fausses alertes sur le normal  : {normal['pred'].mean():.3f}")