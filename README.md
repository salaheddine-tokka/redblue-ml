# Red vs Blue ML

Détecteur ML de comportements suspects (Isolation Forest), évasion simple, puis première correction.
Projet de fin de module « Développement d'applications sécurisées avec Python » (GDNC2 / ENSAF, 2026-2027).

> **Usage pédagogique.** Tous les scénarios « suspects » sont simulés et n'agissent que sur `127.0.0.1` et sur un dossier local `sandbox/`. Aucune attaque réelle.

## Principe

1. **Collecte**: `behavior_collector.py` mesure chaque seconde CPU, IO disque, fichiers créés/s et connexions réseau (psutil).
2. **Scénarios**: activité normale, burst de fichiers, scan de ports (localhost).
3. **Détecteur v1**: Isolation Forest (scikit-learn) entraîné sur l'activité normale uniquement.
4. **Évasion**: le même burst de fichiers est ralenti (20 → 0.3 fichiers/s) pour passer sous le seuil.
5. **Détecteur v2**: features fenêtrées + seuil calibré sur des exemples d'évasion.

## Résultats

| | v1 | v2 |
|---|---|---|
| Burst de fichiers | 100 % | 100 % |
| Scan de ports | 51 % | 100 % |
| Évasion (rythmes de test 5, 1, 0.3 fichiers/s) | 70,5 % | 75,6 % |
| Fausses alertes (normal de test) | 68 % | 8,3 % |

- Une évasion à **0,3 fichier/s** (même rythme que l'activité normale) ne passe qu'à 19 % de détection avec v1, 27 % avec v2: limite réelle du détecteur.
- **Dérive de distribution**: un second lot de données normales (machine plus chargée) a fait monter les fausses alertes de v1 à 68 %.

## Structure

```
behavior_collector.py      agent de collecte
generate_dataset.py        dataset normal / burst / scan
generate_evasion.py        burst ralenti -> data/evasion.csv
generate_normal_extra.py   normal supplémentaire (calibration/test)
scenarios/                 normal.py, file_burst.py, network_scan.py
detector/                  train.py, evaluate_evasion.py, train_v2.py, compare.py
data/                      CSV générés
models/                    model_v1.joblib, model_v2.joblib
```

## Lancer le projet

Python 3.12, Windows.

```
python -m venv venv
venv\Scripts\activate
python -m pip install -r requirements.txt

python generate_dataset.py          # ~8 min, garder le PC au repos
python detector\train.py            # détecteur v1
python generate_evasion.py          # ~3 min
python detector\evaluate_evasion.py # v1 face à l'évasion
python generate_normal_extra.py     # ~4 min
python detector\train_v2.py         # détecteur v2
python detector\compare.py          # graphes v1 / v2
```

## Limites

Une seule machine, scénarios simulés, échantillons réduits (26 lignes par rythme d'évasion). Les métriques CPU/IO dépendent de l'état de la machine, d'où le choix de features fenêtrées pour v2.