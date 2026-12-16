# Nanorobot : microrobots magnétiques imprimables

Un catalogue de 225 microrobots pour 19 domaines de la vie, avec les fichiers d'impression, le pilote magnétique qui les active et les désactive, et la documentation de fabrication. Version 0.2 : chaque robot passe 121 tests automatiques (géométrie imprimable, simulation de nage, firmware), voir [docs/tests.md](docs/tests.md). Ce sont des points de départ à confirmer par une première impression.

![Les six architectures](docs/images/architectures.png)

## Démarrer

```bash
python3 scripts/catalogue.py --stl build/stl      # 225 robots, 210 fichiers STL
python3 scripts/helice.py helice.stl --longueur 150 --tours 4   # un robot sur mesure
python3 controle/calcul/bobines_helmholtz.py --champ 10 --rayon 30
```

Python 3.8 ou plus, sans dépendance externe. Tests : `pip install -r requirements-tests.txt` puis `python -m pytest -q tests`.

## Contenu

| Dossier | Contenu |
| --- | --- |
| [`catalogue/`](catalogue/README.md) | Les 225 robots : usage, architecture, dimensions, fonctionnalisation, vitesse estimée, maturité (JSON, CSV, tableau) |
| `scripts/formes.py` | Six architectures paramétriques : nageur hélicoïdal, nageur à cage, nageur à fourche, culbuteur, rouleau-brosse, millirobot à aimant |
| `scripts/simulation.py` | Simulation de nage, décrochage, sédimentation, roulement et nombre de Reynolds |
| `tests/` | 121 tests automatiques, dont le firmware exécuté sur PC avec un Arduino simulé |
| `scripts/helice.py` | Générateur d'hélice en ligne de commande, matrices d'impression (n x n) et estimation de vitesse et de fréquence de décrochage |
| `design/helice-v1/` | Hélice v1, le premier robot recommandé |
| `controle/firmware/` | Firmware ESP32 du champ magnétique tournant 3 axes (ON, OFF, fréquence, direction, marche arrière, arrêt d'urgence) |
| `controle/calcul/` | Dimensionnement des bobines de Helmholtz |
| [`controle/nomenclature.md`](controle/nomenclature.md) | Pièces et câblage du pilote (environ 130 à 190 €) |
| [`docs/fabrication.md`](docs/fabrication.md) | Étapes de fabrication d'Hélice v1 |
| [`docs/surete.md`](docs/surete.md) | Règles de sûreté |
| [`docs/modele-economique.md`](docs/modele-economique.md) | Kits, formations et services |

## Les six architectures

| Code | Architecture | Taille | Fabrication | Pilotage |
| --- | --- | --- | --- | --- |
| NAG | Nageur hélicoïdal | 60 à 200 µm | Deux photons + Ni/Ti | Champ tournant |
| CAG | Nageur à cage de transport | 80 à 270 µm | Deux photons + Ni/Ti | Champ tournant |
| FOU | Nageur à fourche | 80 à 245 µm | Deux photons + Ni/Ti | Champ tournant puis fixe |
| CUL | Culbuteur | 100 à 400 µm | Deux photons + Ni ou résine magnétique | Champ tournant, roule |
| BRO | Rouleau-brosse | 100 à 300 µm | Deux photons + Ni/Ti | Champ tournant |
| MIL | Millirobot à aimant | 8 à 20 mm | Imprimante résine de bureau + aimant NdFeB | Aimant ou bobines, dans la glycérine |

Deux architectures non imprimables sont aussi décrites dans le catalogue : l'origami ADN (ADN) et le disque optique poussé par la lumière (OPT).

## Activation et désactivation

Aucun robot n'a d'énergie embarquée. Ils bougent seulement sous un champ magnétique extérieur : couper le champ (commande `OFF` ou bouton d'arrêt d'urgence) les arrête. Aucune capacité d'auto-réplication n'est prévue, volontairement.

## Améliorer un robot

1. Choisir un identifiant dans le catalogue, par exemple `ENV-01-CAG-M`.
2. Modifier ses paramètres dans `scripts/catalogue.py` (dictionnaire `ARCH`) ou ajouter un usage dans `USAGES`.
3. Régénérer, imprimer, mesurer, puis consigner la mesure et passer le robot en `v1`.

## Licences

Matériel et fichiers de conception : [CERN-OHL-S 2.0](LICENCE-MATERIEL.txt). Logiciel : [MIT](LICENCE-LOGICIEL.txt).
