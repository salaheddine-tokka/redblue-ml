"""scenarios/file_burst.py - Burst de création de fichiers (simulation)."""
import argparse
import os
import time
from pathlib import Path


def run(duration: int, rate: float, sandbox: Path):
    sandbox.mkdir(parents=True, exist_ok=True)
    delay = 1.0 / rate
    start = time.time()
    n = 0
    print(f"[burst] démarrage: {rate} fichiers/s pendant {duration}s")
    while time.time() - start < duration:
        (sandbox / f"burst_{n:06d}.dat").write_bytes(os.urandom(2048))
        n += 1
        time.sleep(delay)
    print(f"[burst] terminé: {n} fichiers créés")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--duration", type=int, default=30)
    p.add_argument("--rate", type=float, default=100.0, help="fichiers par seconde")
    p.add_argument("--sandbox", type=Path, default=Path("sandbox"))
    a = p.parse_args()
    run(a.duration, a.rate, a.sandbox)