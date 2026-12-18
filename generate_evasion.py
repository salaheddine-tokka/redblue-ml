"""generate_evasion.py - Génère des données d'évasion (burst ralenti)."""
from generate_dataset import DATA, clean_sandbox, run_one

import pandas as pd

RATES = [20, 5, 2, 1, 0.5, 0.3]  # fichiers/s, de plus en plus discret

def main():
    frames = []
    for i, rate in enumerate(RATES, 1):
        print(f"[{i}/{len(RATES)}] evasion --rate {rate} (30s)")
        df = run_one("evasion", ["scenarios/file_burst.py", "--rate", str(rate)], 30)
        df["rate"] = rate
        frames.append(df)

    out = pd.concat(frames, ignore_index=True)
    out["is_suspect"] = 1
    out.to_csv(DATA / "evasion.csv", index=False)
    clean_sandbox()
    print(f"\nTerminé. {len(out)} lignes dans data/evasion.csv")


if __name__ == "__main__":
    main()