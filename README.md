# Nanorobot : microrobots magnétiques imprimables

[![tests](https://github.com/AmineCHABANE/Nanorobot/actions/workflows/tests.yml/badge.svg)](https://github.com/AmineCHABANE/Nanorobot/actions/workflows/tests.yml) · **[English](README.en.md)** · [Références](docs/references.md) · [Citer ce dépôt](CITATION.cff)

**[Boutique : guide, 12 TP corrigés, labo virtuel, dès 9 €](https://aminechabane.github.io/Nanorobot/)** · [Atlas des technologies des nanorobots](https://aminechabane.github.io/Nanorobot/technologies.html) · [Catalogue de 324 microrobots](https://aminechabane.github.io/Nanorobot/catalogue.html) · [Démo gratuite du labo virtuel](https://aminechabane.github.io/Nanorobot/labo-virtuel.html) · [TP gratuit](https://aminechabane.github.io/Nanorobot/tp-gratuit.html) · [Calculateur de bobines de Helmholtz](https://aminechabane.github.io/Nanorobot/bobines-helmholtz-esp32.html)

Un catalogue de 324 microrobots (17 architectures imprimables) pour 19 domaines de la vie, avec les fichiers d'impression, le pilote magnétique qui les active et les désactive, et la documentation de fabrication. Version 0.7 : chaque robot passe les tests automatiques (géométrie imprimable, simulation de nage, firmware), voir [docs/tests.md](docs/tests.md). Ce sont des points de départ à confirmer par une première impression.

![Architectures 1 à 6](docs/images/architectures.png)
![Architectures 7 à 12](docs/images/architectures-v03.png)

## Windows : l'outil tout-en-un

`Nanorobot.exe` réunit le catalogue, l'export des STL, l'hélice sur mesure, le calcul des bobines, l'essaim, la caractérisation et le pilotage, sans ligne de commande. Voir [appli/README.md](appli/README.md).

## Démarrer

```bash
python3 scripts/catalogue.py --stl build/stl      # 324 robots, 309 fichiers STL
python3 scripts/helice.py helice.stl --longueur 150 --tours 4   # un robot sur mesure
python3 controle/calcul/bobines_helmholtz.py --champ 10 --rayon 30
```

Python 3.8 ou plus, sans dépendance externe. Tests : `pip install -r requirements-tests.txt` puis `python -m pytest -q tests`.

## Contenu

| Dossier | Contenu |
| --- | --- |
| [`catalogue/`](catalogue/README.md) | Les 324 robots : usage, architecture, dimensions, fonctionnalisation, vitesse estimée, maturité (JSON, CSV, tableau) |
| `scripts/formes.py` | Dix-sept architectures paramétriques (tableau ci-dessous) |
| `scripts/essaim.py` | Calcule la séquence qui envoie chaque robot d'un trio ou d'un quatuor vers sa propre cible |
| `scripts/recalage.py` | Recale la simulation sur des vitesses mesurées (efficacité magnétique, décrochage) |
| [`controle/web/pilote.html`](controle/web/pilote.html) | Interface de pilotage dans le navigateur (Chrome ou Edge, câble USB), sans installation |
| `controle/pilote_auto/` | Pilote automatique : caméra du microscope, détection du robot, guidage vers une cible, évitement d'obstacles (`--eviter`) |
| `scripts/missions.py` | Missions NU-1 au service de l'humanité (eau propre, diagnostic, agriculture, micro-fabrication, enseignement) : garde-fous, simulation et dessins, voir `humanite/` |
| `scripts/essaim_boucle.py` | Essaim en boucle fermée : corrige chaque robot à partir des positions mesurées |
| [`appli/`](appli/README.md) | Outil tout-en-un (Windows, macOS, Linux) et `Nanorobot.exe` |
| [`docs/idees.md`](docs/idees.md) | Idées et feuille de route |
| [`CHANGELOG.md`](CHANGELOG.md) · [`CONTRIBUTING.md`](CONTRIBUTING.md) | Versions, comment ajouter un robot |
| `scripts/simulation.py` | Simulation de nage, décrochage, sédimentation, roulement et nombre de Reynolds |
| `tests/` | Environ 380 tests automatiques, dont le firmware exécuté sur PC avec un Arduino simulé |
| `controle/pilote_auto/caracteriser.py` | Caractérisation automatique : balayage en fréquence filmé, décrochage mesuré, simulation recalée |
| [`docs/references.md`](docs/references.md) | Bibliographie : la source de chaque modèle et de chaque architecture |
| [`docs/technologies.json`](docs/technologies.json) | Atlas des 24 technologies des micro- et nanorobots ([page web](https://aminechabane.github.io/Nanorobot/technologies.html)) |
| [`docs/protocole-validation.md`](docs/protocole-validation.md) | Protocole de mesure réelle pour recaler la simulation (labo pilote) |
| [`controle/levitation_acoustique/`](controle/levitation_acoustique/) | Lévitation acoustique 40 kHz (ESP32 + L298N) |
| `scripts/helice.py` | Générateur d'hélice en ligne de commande, matrices d'impression (n x n) et estimation de vitesse et de fréquence de décrochage |
| `design/helice-v1/` | Hélice v1, le premier robot recommandé |
| `controle/firmware/` | Firmware ESP32 du champ magnétique tournant 3 axes (ON, OFF, fréquence, direction, marche arrière, arrêt d'urgence) |
| `controle/calcul/` | Dimensionnement des bobines de Helmholtz |
| [`controle/nomenclature.md`](controle/nomenclature.md) | Pièces et câblage du pilote (environ 130 à 190 €) |
| [`docs/fabrication.md`](docs/fabrication.md) | Étapes de fabrication d'Hélice v1 |
| [`docs/surete.md`](docs/surete.md) | Règles de sûreté |
| [`docs/modele-economique.md`](docs/modele-economique.md) | Kits, formations et services |

## Les dix-sept architectures

| Code | Architecture | Taille | Fabrication | Pilotage |
| --- | --- | --- | --- | --- |
| NAG | Nageur hélicoïdal | 60 à 200 µm | Deux photons + Ni/Ti | Champ tournant |
| CAG | Nageur à cage de transport | 80 à 270 µm | Deux photons + Ni/Ti | Champ tournant |
| FOU | Nageur à fourche | 80 à 245 µm | Deux photons + Ni/Ti | Champ tournant puis fixe |
| CUL | Culbuteur | 100 à 400 µm | Deux photons + Ni ou résine magnétique | Champ tournant, roule |
| BRO | Rouleau-brosse | 100 à 300 µm | Deux photons + Ni/Ti | Champ tournant |
| MIL | Millirobot à aimant | 8 à 20 mm | Imprimante résine de bureau + aimant NdFeB | Aimant ou bobines, dans la glycérine |
| FOR | Nageur-foreuse | 60 à 230 µm | Deux photons + Ni/Ti | Champ tournant, visse dans un gel |
| PEL | Pelleteuse | 100 à 450 µm | Deux photons + Ni | Champ tournant, pousse devant lui |
| AGI | Barreau agitateur | 80 à 300 µm | Deux photons + Ni/Ti | Tourne sur place |
| SPH | Sphère roulante Janus | 30 à 120 µm | Deux photons + demi-couche Ni | Roule sur une surface |
| CUM | Culbuteur millimétrique | 6 à 16 mm | Résine de bureau + aimant | Roule, dans la glycérine |
| DUO | Duo à adressage sélectif | 2 robots | Deux photons + Ni/Ti | Une fréquence fait nager l'un sans l'autre |
| TRI | Trio à trajectoires indépendantes | 3 robots | Deux photons + Ni/Ti | 3 fréquences enchaînées : chaque robot va à sa cible |
| QUA | Quatuor à trajectoires indépendantes | 4 robots | Deux photons + Ni/Ti | 4 fréquences enchaînées |
| NAF | Nageur biodégradable | 60 à 200 µm | Deux photons + fer, sans titane | Champ tournant, puis se dissout |
| CUB | Cube modulaire à bille aimantée | 3 à 8 mm | Résine de bureau + bille NdFeB | Roule ; les cubes s'assemblent seuls |
| PIN | Pince à deux billes aimantées | 6 à 12 mm de bras | Résine flexible + 2 billes NdFeB | Champ fixe : serre ou ouvre selon sa direction |

Deux architectures non imprimables sont aussi décrites dans le catalogue : l'origami ADN (ADN) et le disque optique poussé par la lumière (OPT).

## Piloter

- **Navigateur** : ouvrir `controle/web/pilote.html` dans Chrome ou Edge, brancher l'ESP32 en USB, cliquer sur « Connecter ». Échap ou le bouton rouge coupent le champ.
- **Essaim** : `python3 scripts/essaim.py QUA 100 -200 300 -400` (ou `TRI --2d x1 y1 x2 y2 x3 y3` pour des cibles en 2D) puis coller le résultat dans l'onglet Séquence.
- **Caméra** : `pilote_auto.py --rotation-camera 90 --helice-gauche` si l'image est tournée par rapport aux bobines ou si le robot part à l'envers.
- **Calibration** : capteur Hall SS49E sur GPIO 34, commande `CALAUTO 0`, `1` puis `2`.
- **Caractérisation** : `python3 controle/pilote_auto/caracteriser.py --port /dev/ttyUSB0 --um-par-px 2.5 --robot FAB-07-NAG-M` balaie 1 à 60 Hz, filme, et donne la fréquence de décrochage réelle et l'efficacité magnétique à reporter dans la simulation.
- **Commandes du firmware** : `ON`, `OFF`, `F`, `B`, `DIR`, `REV`, `SENS`, `HOLD`, `CAL`, `CALAUTO`, `SEQ ADD/RUN/LIST/CLEAR`, `STATUS`.

## Activation et désactivation

Aucun robot n'a d'énergie embarquée. Ils bougent seulement sous un champ magnétique extérieur : couper le champ (commande `OFF` ou bouton d'arrêt d'urgence) les arrête. Aucune capacité d'auto-réplication n'est prévue, volontairement.

## Améliorer un robot

1. Choisir un identifiant dans le catalogue, par exemple `ENV-01-CAG-M`.
2. Modifier ses paramètres dans `scripts/catalogue.py` (dictionnaire `ARCH`) ou ajouter un usage dans `USAGES`.
3. Régénérer, imprimer, mesurer, puis consigner la mesure et passer le robot en `v1`.

## Contribuer et citer

Partagez vos impressions et vos mesures avec le modèle d'issue « Résultat d'impression » : chaque mesure recale la simulation pour tout le monde. Voir [CONTRIBUTING.md](CONTRIBUTING.md), [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) et [CITATION.cff](CITATION.cff).

## Licences

Matériel et fichiers de conception : [CERN-OHL-S 2.0](LICENCE-MATERIEL.txt). Logiciel : [MIT](LICENCE-LOGICIEL.txt).
