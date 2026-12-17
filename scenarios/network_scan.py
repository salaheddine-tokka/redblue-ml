"""scenarios/network_scan.py - Scan de ports simulé (localhost uniquement)."""
import argparse
import socket
import time


def open_listeners(count: int) -> list:
    listeners = []
    for _ in range(count):
        s = socket.socket()
        s.bind(("127.0.0.1", 0))
        s.listen(5)
        listeners.append(s)
    return listeners


def run(duration: int, ports: int, rate: float):
    listeners = open_listeners(ports)
    targets = [s.getsockname()[1] for s in listeners]
    delay = 1.0 / rate
    start = time.time()
    rounds = 0
    probes = 0
    print(f"[scan] démarrage: {ports} ports à {rate} ports/s pendant {duration}s")
    try:
        while time.time() - start < duration:
            held = []
            for port in targets:
                if time.time() - start >= duration:
                    break
                try:
                    c = socket.create_connection(("127.0.0.1", port), timeout=0.5)
                    held.append(c)  # connexion gardée ouverte pendant le tour
                except OSError:
                    pass
                probes += 1
                time.sleep(delay)
            for c in held:
                c.close()
            rounds += 1
    finally:
        for s in listeners:
            s.close()
    print(f"[scan] terminé: {probes} sondes sur {rounds} tour(s)")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--duration", type=int, default=30)
    p.add_argument("--ports", type=int, default=50, help="nombre de ports ciblés")
    p.add_argument("--rate", type=float, default=50.0, help="ports sondés par seconde")
    a = p.parse_args()
    run(a.duration, a.ports, a.rate)