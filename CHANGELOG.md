# Journal des versions

## v0.5 (16 décembre 2026)
- **Revue** : le pilote automatique ignorait l'orientation de la caméra et le sens de l'hélice ; ajout de `--rotation-camera`, `--helice-gauche` et de la commande firmware `SENS 1|-1` (absolue).
- **QA** : test aléatoire (fuzzing) des 15 architectures ; 20 robots cassés trouvés (nombre de tours non entier, hélice du millirobot hors du socle), tous corrigés par des soudures sphériques aux jonctions. Le test reste dans la suite.
- **R&D** : essaim en 2D (`scripts/essaim.py --2d`), nageur biodégradable en fer (NAF), revêtements Ni / Fe / Co dans la simulation, détection et suivi de plusieurs robots à la fois.
- Catalogue : 300 robots, 285 STL.

## v0.4
Trio et quatuor à trajectoires indépendantes, séquences `SEQ`, calibration `CALAUTO`, interface web, recalage sur mesures.

## v0.3
Six nouvelles architectures (foreuse, pelleteuse, agitateur, sphère Janus, culbuteur millimétrique, duo), pilote automatique par caméra.

## v0.2
Tests automatiques (géométrie, physique, firmware sur PC), corrections des cages et anneaux, millirobots en glycérine, CI.

## v0.1
Catalogue de 225 robots, pilote ESP32, calculateur de bobines, guide de fabrication.
