"""detector/plot_scores.py - Distribution des scores d'anomalie par scénario."""
import joblib
import matplotlib.pyplot as plt
import pandas as pd

FEATURES = [
    "cpu_percent", "io_read_bytes", "io_write_bytes",
    "files_created", "net_connections", "distinct_remote_ports",
]

model = joblib.load("models/model_v1.joblib")
normal = pd.read_csv("data/normal.csv")
suspect = pd.read_csv("data/suspect.csv")

split = int(len(normal) * 0.8)
test = pd.concat([normal.iloc[split:], suspect], ignore_index=True)
test["score"] = model.decision_function(test[FEATURES])

colors = {"normal": "tab:green", "burst": "tab:red", "scan": "tab:orange"}
plt.figure(figsize=(9, 5))
for label, group in test.groupby("label"):
    plt.hist(group["score"], bins=25, alpha=0.6, label=label, color=colors[label])
plt.axvline(0, color="black", linestyle="--", label="seuil de détection")
plt.xlabel("Score d'anomalie (plus bas = plus suspect)")
plt.ylabel("Nombre d'échantillons")
plt.title("Détecteur v1: scores par scénario")
plt.legend()
plt.tight_layout()
plt.show()