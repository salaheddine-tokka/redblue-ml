"""generate_normal_extra.py - Données normales supplémentaires (calibration/test)."""
import pandas as pd

from generate_dataset import DATA, TMP, clean_sandbox, run_one

RUNS = 6


def main():
    frames = []
    for i in range(1, RUNS + 1):
        print(f"[{i}/{RUNS}] normal (40s)")
        frames.append(run_one("normal", ["scenarios/normal.py"], 40))
    out = pd.concat(frames, ignore_index=True)
    out["is_suspect"] = 0
    out.to_csv(DATA / "normal_extra.csv", index=False)
    TMP.unlink(missing_ok=True)
    clean_sandbox()
    print(f"\nTerminé. {len(out)} lignes dans data/normal_extra.csv")


if __name__ == "__main__":
    main()