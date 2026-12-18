"""detector/train.py - Entraînement du détecteur Isolation Forest (v1)."""
from pathlib import Path

import joblib
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

FEATURES = [
    "cpu_percent", "io_read_bytes", "io_write_bytes",
    "files_created", "net_connections", "distinct_remote_ports",
]
MODEL_PATH = Path("models/model_v1.joblib")


def main():
    normal = pd.read_csv("data/normal.csv")
    suspect = pd.read_csv("data/suspect.csv")

    split = int(len(normal) * 0.8)
    train = normal.iloc[:split]
    test = pd.concat([normal.iloc[split:], suspect], ignore_index=True)
    print(f"train: {len(train)} lignes normales")
    print(f"test : {(test.is_suspect == 0).sum()} normales + {(test.is_suspect == 1).sum()} suspectes\n")

    model = make_pipeline(
        StandardScaler(),
        IsolationForest(n_estimators=200, contamination=0.05, random_state=42),
    )
    model.fit(train[FEATURES])

    test["pred"] = (model.predict(test[FEATURES]) == -1).astype(int)

    print("Matrice de confusion (lignes = réel, colonnes = prédit):")
    print("            normal  suspect")
    cm = confusion_matrix(test["is_suspect"], test["pred"])
    print(f"normal      {cm[0][0]:5d}  {cm[0][1]:5d}")
    print(f"suspect     {cm[1][0]:5d}  {cm[1][1]:5d}\n")

    print(classification_report(
        test["is_suspect"], test["pred"],
        target_names=["normal", "suspect"], digits=3,
    ))

    print("Taux de détection par scénario:")
    print(test.groupby("label")["pred"].mean().round(3).to_string())

    MODEL_PATH.parent.mkdir(exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    print(f"\nModèle sauvegardé: {MODEL_PATH}")


if __name__ == "__main__":
    main()