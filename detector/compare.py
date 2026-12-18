"""detector/compare.py - Comparaison v1 / v2."""
import joblib
import matplotlib.pyplot as plt
import pandas as pd

FEATURES_V1 = [
    "cpu_percent", "io_read_bytes", "io_write_bytes",
    "files_created", "net_connections", "distinct_remote_ports",
]
RUN = 72

bundle = joblib.load("models/model_v2.joblib")
m2, thr, F2, W = bundle["model"], bundle["threshold"], bundle["features"], bundle["window"]
v1 = joblib.load("models/model_v1.joblib")


def add_window(df):
    df = df.copy()
    run_id = (df["timestamp"].diff() > 3).cumsum()
    df["files_roll10"] = df.groupby(run_id)["files_created"].transform(
        lambda s: s.rolling(W, min_periods=1).mean()
    )
    return df


def det(df):
    d1 = (v1.predict(df[FEATURES_V1]) == -1).mean()
    d2 = (m2.decision_function(df[F2]) <= thr).mean()
    return d1, d2


suspect = add_window(pd.read_csv("data/suspect.csv"))
evasion = add_window(pd.read_csv("data/evasion.csv"))
extra = add_window(pd.read_csv("data/normal_extra.csv"))
eval_norm = extra.iloc[2 * RUN:]
test_ev = evasion[evasion["rate"].isin([5.0, 1.0, 0.3])]

cats = ["Burst", "Scan", "Évasion (test)", "Fausses alertes"]
data = [
    det(suspect[suspect["label"] == "burst"]),
    det(suspect[suspect["label"] == "scan"]),
    det(test_ev),
    det(eval_norm),
]
v1_vals = [d[0] for d in data]
v2_vals = [d[1] for d in data]

rates = sorted(evasion["rate"].unique())
by_rate = [det(evasion[evasion["rate"] == r]) for r in rates]

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5))

x = range(len(cats))
ax1.bar([i - 0.2 for i in x], v1_vals, 0.4, label="v1", color="tab:gray")
ax1.bar([i + 0.2 for i in x], v2_vals, 0.4, label="v2", color="tab:blue")
ax1.set_xticks(list(x))
ax1.set_xticklabels(cats)
ax1.set_ylim(0, 1.1)
ax1.set_ylabel("Taux")
ax1.set_title("v1 vs v2 (fausses alertes: plus bas = mieux)")
ax1.legend()

ax2.plot(rates, [d[0] for d in by_rate], "o-", label="v1", color="tab:gray")
ax2.plot(rates, [d[1] for d in by_rate], "o-", label="v2", color="tab:blue")
ax2.set_xscale("log")
ax2.set_xlabel("Rythme d'évasion (fichiers/s, échelle log)")
ax2.set_ylabel("Taux de détection")
ax2.set_ylim(0, 1.1)
ax2.set_title("Détection selon le rythme de l'évasion")
ax2.legend()

plt.tight_layout()
plt.show()