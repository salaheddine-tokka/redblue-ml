"""behavior_collector.py - Agent de collecte de métriques comportementales."""
import argparse
import csv
import os
import time
from pathlib import Path

import psutil

FIELDS = [
    "timestamp", "cpu_percent", "io_read_bytes", "io_write_bytes",
    "files_created", "net_connections", "distinct_remote_ports", "label",
]


def list_files(directory: Path) -> set:
    return set(os.listdir(directory)) if directory.exists() else set()


def net_stats() -> tuple:
    try:
        conns = psutil.net_connections(kind="inet")
    except psutil.AccessDenied:
        return 0, 0
    ports = {c.raddr.port for c in conns if c.raddr}
    return len(conns), len(ports)


def collect(duration: int, interval: float, label: str, out: Path, watch_dir: Path):
    watch_dir.mkdir(parents=True, exist_ok=True)
    out.parent.mkdir(parents=True, exist_ok=True)
    write_header = not out.exists()

    psutil.cpu_percent(interval=None)  # amorçage
    prev_io = psutil.disk_io_counters()
    prev_files = list_files(watch_dir)
    prev_t = time.time()
    start = prev_t

    with open(out, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        if write_header:
            writer.writeheader()

        print(f"[collector] label={label} duration={duration}s -> {out}")
        try:
            while time.time() - start < duration:
                time.sleep(interval)
                now = time.time()
                dt = now - prev_t

                io = psutil.disk_io_counters()
                files = list_files(watch_dir)
                conns, ports = net_stats()

                row = {
                    "timestamp": round(now, 2),
                    "cpu_percent": psutil.cpu_percent(interval=None),
                    "io_read_bytes": round((io.read_bytes - prev_io.read_bytes) / dt),
                    "io_write_bytes": round((io.write_bytes - prev_io.write_bytes) / dt),
                    "files_created": round(len(files - prev_files) / dt, 2),
                    "net_connections": conns,
                    "distinct_remote_ports": ports,
                    "label": label,
                }
                writer.writerow(row)
                f.flush()
                print(row)

                prev_io, prev_files, prev_t = io, files, now
        except KeyboardInterrupt:
            print("\n[collector] arrêté par l'utilisateur")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Collecteur de métriques comportementales")
    p.add_argument("--duration", type=int, default=30, help="durée en secondes")
    p.add_argument("--interval", type=float, default=1.0, help="intervalle d'échantillonnage")
    p.add_argument("--label", default="normal", help="normal | burst | scan | evasion")
    p.add_argument("--out", type=Path, default=Path("data/test.csv"))
    p.add_argument("--watch-dir", type=Path, default=Path("sandbox"))
    a = p.parse_args()
    collect(a.duration, a.interval, a.label, a.out, a.watch_dir)