"""scenarios/normal.py - Activité normale simulée."""
import argparse
import random
import socket
import time
from pathlib import Path


def run(duration: int, sandbox: Path):
    sandbox.mkdir(parents=True, exist_ok=True)

    # Une seule connexion locale, comme une appli normale
    server = socket.socket()
    server.bind(("127.0.0.1", 0))
    server.listen(1)
    port = server.getsockname()[1]
    client = socket.create_connection(("127.0.0.1", port))
    conn, _ = server.accept()

    start = time.time()
    n = 0
    print(f"[normal] démarrage pour {duration}s")
    try:
        while time.time() - start < duration:
            time.sleep(random.uniform(1.5, 3.5))

            # Écriture occasionnelle d'un petit fichier
            if random.random() < 0.7:
                (sandbox / f"normal_{int(time.time()*1000)}.txt").write_text(
                    "note " * random.randint(10, 200)
                )
                n += 1

            # Petit échange réseau local
            client.sendall(b"ping")
            conn.recv(16)

            # Un peu de CPU
            sum(i * i for i in range(random.randint(10_000, 200_000)))
    finally:
        client.close()
        conn.close()
        server.close()
    print(f"[normal] terminé: {n} fichiers créés")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--duration", type=int, default=30)
    p.add_argument("--sandbox", type=Path, default=Path("sandbox"))
    a = p.parse_args()
    run(a.duration, a.sandbox)