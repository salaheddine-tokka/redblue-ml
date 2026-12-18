"""generate_dataset.py - Génère le dataset normal / suspect."""
import shutil
import subprocess
import sys
import time
from pathlib import Path

import pandas as pd

PY = sys.executable
DATA = Path("data")
TMP = DATA / "_tmp.csv"
SANDBOX = Path("sandbox")
TRIM = 2  # lignes ignorées au début et à la fin de chaque run

# (label, commande du scénario, durée du run en secondes)
PLAN = (
    [("normal", ["scenarios/normal.py"], 40)] * 6
    + [("burst", ["scenarios/file_burst.py", "--rate", str(r)], 30) for r in (60, 100, 150, 200)]
    + [("scan", ["scenarios/network_scan.py", "--ports", str(p), "--rate", str(p)], 30) for p in (30, 50, 80, 100)]
)


def clean_sandbox():
    if SANDBOX.exists():
        shutil.rmtree(SANDBOX)
    SANDBOX.mkdir()


def run_one(label, scenario_cmd, duration):
    clean_sandbox()
    if TMP.exists():
        TMP.unlink()

    collector = subprocess.Popen(
        [PY, "behavior_collector.py", "--duration", str(duration),
         "--label", label, "--out", str(TMP)],
        stdout=subprocess.DEVNULL,
    )
    time.sleep(2)  # le scénario démarre 2s après le collecteur
    scenario = subprocess.Popen(
        [PY, *scenario_cmd, "--duration", str(duration - 4)],
        stdout=subprocess.DEVNULL,
    )
    scenario.wait()
    collector.wait()

    df = pd.read_csv(TMP)
    return df.iloc[TRIM:-TRIM]


def main():
    DATA.mkdir(exist_ok=True)
    frames = []
    for i, (label, cmd, duration) in enumerate(PLAN, 1):
        print(f"[{i}/{len(PLAN)}] {label:7s} {' '.join(cmd[1:])} ({duration}s)")
        frames.append(run_one(label, cmd, duration))

    df = pd.concat(frames, ignore_index=True)
    df["is_suspect"] = (df["label"] != "normal").astype(int)

    df[df["is_suspect"] == 0].to_csv(DATA / "normal.csv", index=False)
    df[df["is_suspect"] == 1].to_csv(DATA / "suspect.csv", index=False)

    TMP.unlink(missing_ok=True)
    clean_sandbox()
    print(f"\nTerminé. normal: {(df.is_suspect == 0).sum()} lignes, "
          f"suspect: {(df.is_suspect == 1).sum()} lignes")


if __name__ == "__main__":
    main()