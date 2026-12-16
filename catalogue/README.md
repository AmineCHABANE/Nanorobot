# Catalogue des robots (version 0.2)

225 robots sur 19 domaines. Les performances sont simulées (scripts/simulation.py) au point de fonctionnement : 70 % de la fréquence de décrochage, plafonnée par le pilote. À recaler sur les premières mesures. Données complètes : `catalogue.json` et `catalogue.csv`.

| Domaine | Robots |
| --- | --- |
| [Fabrication](#fabrication) | 36 |
| [Électronique](#électronique) | 12 |
| [Énergie](#énergie) | 9 |
| [Environnement et eau](#environnement-et-eau) | 24 |
| [Agriculture](#agriculture) | 12 |
| [Alimentation](#alimentation) | 9 |
| [Santé (préclinique)](#santé-préclinique) | 30 |
| [Pharmacie](#pharmacie) | 6 |
| [Recherche et biologie](#recherche-et-biologie) | 24 |
| [Chimie](#chimie) | 9 |
| [Matériaux et construction](#matériaux-et-construction) | 6 |
| [Textile](#textile) | 6 |
| [Cosmétique](#cosmétique) | 3 |
| [Optique](#optique) | 3 |
| [Métrologie](#métrologie) | 6 |
| [Patrimoine](#patrimoine) | 6 |
| [Espace](#espace) | 6 |
| [Éducation](#éducation) | 9 |
| [Art et design](#art-et-design) | 9 |

## Fabrication

| Identifiant | Usage | Architecture | Dimensions | Fonctionnalisation | Liquide | Fréquence (Hz) | Vitesse simulée | Maturité |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `FAB-01-FOU-S` | Micro-assemblage de billes et puces de 10-200 µm | Nageur à fourche | L80 x D20, fourche 12 µm | Aucune | eau | 60.0 | 270 µm/s | Démontré en laboratoire |
| `FAB-01-FOU-M` | Micro-assemblage de billes et puces de 10-200 µm | Nageur à fourche | L120 x D30, fourche 20 µm | Aucune | eau | 54.1 | 393 µm/s | Démontré en laboratoire |
| `FAB-01-FOU-L` | Micro-assemblage de billes et puces de 10-200 µm | Nageur à fourche | L200 x D50, fourche 40 µm | Aucune | eau | 29.4 | 293 µm/s | Démontré en laboratoire |
| `FAB-01-CUL-S` | Micro-assemblage de billes et puces de 10-200 µm | Culbuteur (microtumbler) | 100 x 50 x 15 µm | Aucune | eau | 5.0 | 575 µm/s | Démontré en laboratoire |
| `FAB-01-CUL-M` | Micro-assemblage de billes et puces de 10-200 µm | Culbuteur (microtumbler) | 200 x 100 x 30 µm | Aucune | eau | 5.0 | 1.15e+03 µm/s | Démontré en laboratoire |
| `FAB-01-CUL-L` | Micro-assemblage de billes et puces de 10-200 µm | Culbuteur (microtumbler) | 400 x 200 x 50 µm | Aucune | eau | 5.0 | 2.25e+03 µm/s | Démontré en laboratoire |
| `FAB-02-FOU-S` | Tri de micro-pièces défectueuses dans un canal | Nageur à fourche | L80 x D20, fourche 12 µm | Aucune | eau | 60.0 | 270 µm/s | Démontré en laboratoire |
| `FAB-02-FOU-M` | Tri de micro-pièces défectueuses dans un canal | Nageur à fourche | L120 x D30, fourche 20 µm | Aucune | eau | 54.1 | 393 µm/s | Démontré en laboratoire |
| `FAB-02-FOU-L` | Tri de micro-pièces défectueuses dans un canal | Nageur à fourche | L200 x D50, fourche 40 µm | Aucune | eau | 29.4 | 293 µm/s | Démontré en laboratoire |
| `FAB-02-CUL-S` | Tri de micro-pièces défectueuses dans un canal | Culbuteur (microtumbler) | 100 x 50 x 15 µm | Aucune | eau | 5.0 | 575 µm/s | Démontré en laboratoire |
| `FAB-02-CUL-M` | Tri de micro-pièces défectueuses dans un canal | Culbuteur (microtumbler) | 200 x 100 x 30 µm | Aucune | eau | 5.0 | 1.15e+03 µm/s | Démontré en laboratoire |
| `FAB-02-CUL-L` | Tri de micro-pièces défectueuses dans un canal | Culbuteur (microtumbler) | 400 x 200 x 50 µm | Aucune | eau | 5.0 | 2.25e+03 µm/s | Démontré en laboratoire |
| `FAB-03-BRO-S` | Nettoyage de micro-canaux de puces microfluidiques | Rouleau-brosse | L100 x D40 µm | Surface hydrophobe (silane) | eau | 5.0 | 471 µm/s | Recherche active |
| `FAB-03-BRO-M` | Nettoyage de micro-canaux de puces microfluidiques | Rouleau-brosse | L150 x D60 µm | Surface hydrophobe (silane) | eau | 5.0 | 707 µm/s | Recherche active |
| `FAB-03-BRO-L` | Nettoyage de micro-canaux de puces microfluidiques | Rouleau-brosse | L300 x D120 µm | Surface hydrophobe (silane) | eau | 5.0 | 1.41e+03 µm/s | Recherche active |
| `FAB-03-NAG-S` | Nettoyage de micro-canaux de puces microfluidiques | Nageur hélicoïdal | L60 x D15 µm | Surface hydrophobe (silane) | eau | 60.0 | 252 µm/s | Recherche active |
| `FAB-03-NAG-M` | Nettoyage de micro-canaux de puces microfluidiques | Nageur hélicoïdal | L100 x D30 µm | Surface hydrophobe (silane) | eau | 60.0 | 428 µm/s | Recherche active |
| `FAB-03-NAG-L` | Nettoyage de micro-canaux de puces microfluidiques | Nageur hélicoïdal | L200 x D50 µm | Surface hydrophobe (silane) | eau | 46.0 | 562 µm/s | Recherche active |
| `FAB-04-CAG-S` | Dépôt de micro-gouttes de colle ou de résine | Nageur à cage de transport | L80 x D20, cage 25 µm | Cage chargée d'un gel | eau | 55.0 | 225 µm/s | Concept à valider |
| `FAB-04-CAG-M` | Dépôt de micro-gouttes de colle ou de résine | Nageur à cage de transport | L120 x D30, cage 40 µm | Cage chargée d'un gel | eau | 27.7 | 180 µm/s | Concept à valider |
| `FAB-04-CAG-L` | Dépôt de micro-gouttes de colle ou de résine | Nageur à cage de transport | L200 x D50, cage 70 µm | Cage chargée d'un gel | eau | 16.8 | 154 µm/s | Concept à valider |
| `FAB-05-BRO-S` | Polissage local de micro-surfaces | Rouleau-brosse | L100 x D40 µm | Poils chargés d'abrasif | eau | 5.0 | 471 µm/s | Concept à valider |
| `FAB-05-BRO-M` | Polissage local de micro-surfaces | Rouleau-brosse | L150 x D60 µm | Poils chargés d'abrasif | eau | 5.0 | 707 µm/s | Concept à valider |
| `FAB-05-BRO-L` | Polissage local de micro-surfaces | Rouleau-brosse | L300 x D120 µm | Poils chargés d'abrasif | eau | 5.0 | 1.41e+03 µm/s | Concept à valider |
| `FAB-06-FOU-S` | Transport de micro-lentilles optiques | Nageur à fourche | L80 x D20, fourche 12 µm | Aucune | eau | 60.0 | 270 µm/s | Recherche active |
| `FAB-06-FOU-M` | Transport de micro-lentilles optiques | Nageur à fourche | L120 x D30, fourche 20 µm | Aucune | eau | 54.1 | 393 µm/s | Recherche active |
| `FAB-06-FOU-L` | Transport de micro-lentilles optiques | Nageur à fourche | L200 x D50, fourche 40 µm | Aucune | eau | 29.4 | 293 µm/s | Recherche active |
| `FAB-07-NAG-S` | Mélange dans des micro-réacteurs | Nageur hélicoïdal | L60 x D15 µm | Aucune | eau | 60.0 | 252 µm/s | Démontré en laboratoire |
| `FAB-07-NAG-M` | Mélange dans des micro-réacteurs | Nageur hélicoïdal | L100 x D30 µm | Aucune | eau | 60.0 | 428 µm/s | Démontré en laboratoire |
| `FAB-07-NAG-L` | Mélange dans des micro-réacteurs | Nageur hélicoïdal | L200 x D50 µm | Aucune | eau | 46.0 | 562 µm/s | Démontré en laboratoire |
| `FAB-08-FOU-S` | Assemblage de micro-ressorts et micro-engrenages (horlogerie) | Nageur à fourche | L80 x D20, fourche 12 µm | Aucune | eau | 60.0 | 270 µm/s | Recherche active |
| `FAB-08-FOU-M` | Assemblage de micro-ressorts et micro-engrenages (horlogerie) | Nageur à fourche | L120 x D30, fourche 20 µm | Aucune | eau | 54.1 | 393 µm/s | Recherche active |
| `FAB-08-FOU-L` | Assemblage de micro-ressorts et micro-engrenages (horlogerie) | Nageur à fourche | L200 x D50, fourche 40 µm | Aucune | eau | 29.4 | 293 µm/s | Recherche active |
| `FAB-09-CAG-S` | Lubrification ponctuelle de micro-mécanismes | Nageur à cage de transport | L80 x D20, cage 25 µm | Cage chargée d'huile en gel | eau | 55.0 | 225 µm/s | Concept à valider |
| `FAB-09-CAG-M` | Lubrification ponctuelle de micro-mécanismes | Nageur à cage de transport | L120 x D30, cage 40 µm | Cage chargée d'huile en gel | eau | 27.7 | 180 µm/s | Concept à valider |
| `FAB-09-CAG-L` | Lubrification ponctuelle de micro-mécanismes | Nageur à cage de transport | L200 x D50, cage 70 µm | Cage chargée d'huile en gel | eau | 16.8 | 154 µm/s | Concept à valider |

## Électronique

| Identifiant | Usage | Architecture | Dimensions | Fonctionnalisation | Liquide | Fréquence (Hz) | Vitesse simulée | Maturité |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `ELE-01-FOU-S` | Placement de micro-LED | Nageur à fourche | L80 x D20, fourche 12 µm | Aucune | eau | 60.0 | 270 µm/s | Recherche active |
| `ELE-01-FOU-M` | Placement de micro-LED | Nageur à fourche | L120 x D30, fourche 20 µm | Aucune | eau | 54.1 | 393 µm/s | Recherche active |
| `ELE-01-FOU-L` | Placement de micro-LED | Nageur à fourche | L200 x D50, fourche 40 µm | Aucune | eau | 29.4 | 293 µm/s | Recherche active |
| `ELE-02-CAG-S` | Réparation de pistes par apport de particules conductrices | Nageur à cage de transport | L80 x D20, cage 25 µm | Particules d'argent dans la cage | eau | 55.0 | 225 µm/s | Concept à valider |
| `ELE-02-CAG-M` | Réparation de pistes par apport de particules conductrices | Nageur à cage de transport | L120 x D30, cage 40 µm | Particules d'argent dans la cage | eau | 27.7 | 180 µm/s | Concept à valider |
| `ELE-02-CAG-L` | Réparation de pistes par apport de particules conductrices | Nageur à cage de transport | L200 x D50, cage 70 µm | Particules d'argent dans la cage | eau | 16.8 | 154 µm/s | Concept à valider |
| `ELE-03-BRO-S` | Dépoussiérage de capteurs d'image | Rouleau-brosse | L100 x D40 µm | Poils antistatiques (revêtement conducteur) | eau | 5.0 | 471 µm/s | Concept à valider |
| `ELE-03-BRO-M` | Dépoussiérage de capteurs d'image | Rouleau-brosse | L150 x D60 µm | Poils antistatiques (revêtement conducteur) | eau | 5.0 | 707 µm/s | Concept à valider |
| `ELE-03-BRO-L` | Dépoussiérage de capteurs d'image | Rouleau-brosse | L300 x D120 µm | Poils antistatiques (revêtement conducteur) | eau | 5.0 | 1.41e+03 µm/s | Concept à valider |
| `ELE-04-CUL-S` | Inspection de soudures de micro-composants | Culbuteur (microtumbler) | 100 x 50 x 15 µm | Marqueur fluorescent | eau | 5.0 | 575 µm/s | Concept à valider |
| `ELE-04-CUL-M` | Inspection de soudures de micro-composants | Culbuteur (microtumbler) | 200 x 100 x 30 µm | Marqueur fluorescent | eau | 5.0 | 1.15e+03 µm/s | Concept à valider |
| `ELE-04-CUL-L` | Inspection de soudures de micro-composants | Culbuteur (microtumbler) | 400 x 200 x 50 µm | Marqueur fluorescent | eau | 5.0 | 2.25e+03 µm/s | Concept à valider |

## Énergie

| Identifiant | Usage | Architecture | Dimensions | Fonctionnalisation | Liquide | Fréquence (Hz) | Vitesse simulée | Maturité |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `ENE-01-CUL-S` | Recherche de micro-fissures sur cellules solaires | Culbuteur (microtumbler) | 100 x 50 x 15 µm | Marqueur fluorescent | eau | 5.0 | 575 µm/s | Concept à valider |
| `ENE-01-CUL-M` | Recherche de micro-fissures sur cellules solaires | Culbuteur (microtumbler) | 200 x 100 x 30 µm | Marqueur fluorescent | eau | 5.0 | 1.15e+03 µm/s | Concept à valider |
| `ENE-01-CUL-L` | Recherche de micro-fissures sur cellules solaires | Culbuteur (microtumbler) | 400 x 200 x 50 µm | Marqueur fluorescent | eau | 5.0 | 2.25e+03 µm/s | Concept à valider |
| `ENE-02-NAG-S` | Brassage d'électrolyte dans des micro-batteries de test | Nageur hélicoïdal | L60 x D15 µm | Revêtement Ti inerte | eau | 60.0 | 252 µm/s | Concept à valider |
| `ENE-02-NAG-M` | Brassage d'électrolyte dans des micro-batteries de test | Nageur hélicoïdal | L100 x D30 µm | Revêtement Ti inerte | eau | 60.0 | 428 µm/s | Concept à valider |
| `ENE-02-NAG-L` | Brassage d'électrolyte dans des micro-batteries de test | Nageur hélicoïdal | L200 x D50 µm | Revêtement Ti inerte | eau | 46.0 | 562 µm/s | Concept à valider |
| `ENE-03-BRO-S` | Nettoyage de micro-pores de membranes de piles à combustible | Rouleau-brosse | L100 x D40 µm | Aucune | eau | 5.0 | 471 µm/s | Concept à valider |
| `ENE-03-BRO-M` | Nettoyage de micro-pores de membranes de piles à combustible | Rouleau-brosse | L150 x D60 µm | Aucune | eau | 5.0 | 707 µm/s | Concept à valider |
| `ENE-03-BRO-L` | Nettoyage de micro-pores de membranes de piles à combustible | Rouleau-brosse | L300 x D120 µm | Aucune | eau | 5.0 | 1.41e+03 µm/s | Concept à valider |

## Environnement et eau

| Identifiant | Usage | Architecture | Dimensions | Fonctionnalisation | Liquide | Fréquence (Hz) | Vitesse simulée | Maturité |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `ENV-01-CAG-S` | Capture de microplastiques dans l'eau | Nageur à cage de transport | L80 x D20, cage 25 µm | Surface hydrophobe | eau | 55.0 | 225 µm/s | Recherche active |
| `ENV-01-CAG-M` | Capture de microplastiques dans l'eau | Nageur à cage de transport | L120 x D30, cage 40 µm | Surface hydrophobe | eau | 27.7 | 180 µm/s | Recherche active |
| `ENV-01-CAG-L` | Capture de microplastiques dans l'eau | Nageur à cage de transport | L200 x D50, cage 70 µm | Surface hydrophobe | eau | 16.8 | 154 µm/s | Recherche active |
| `ENV-01-BRO-S` | Capture de microplastiques dans l'eau | Rouleau-brosse | L100 x D40 µm | Surface hydrophobe | eau | 5.0 | 471 µm/s | Recherche active |
| `ENV-01-BRO-M` | Capture de microplastiques dans l'eau | Rouleau-brosse | L150 x D60 µm | Surface hydrophobe | eau | 5.0 | 707 µm/s | Recherche active |
| `ENV-01-BRO-L` | Capture de microplastiques dans l'eau | Rouleau-brosse | L300 x D120 µm | Surface hydrophobe | eau | 5.0 | 1.41e+03 µm/s | Recherche active |
| `ENV-02-NAG-S` | Collecte de métaux lourds dissous | Nageur hélicoïdal | L60 x D15 µm | Thiols sur or ou chitosane | eau | 60.0 | 252 µm/s | Recherche active |
| `ENV-02-NAG-M` | Collecte de métaux lourds dissous | Nageur hélicoïdal | L100 x D30 µm | Thiols sur or ou chitosane | eau | 60.0 | 428 µm/s | Recherche active |
| `ENV-02-NAG-L` | Collecte de métaux lourds dissous | Nageur hélicoïdal | L200 x D50 µm | Thiols sur or ou chitosane | eau | 46.0 | 562 µm/s | Recherche active |
| `ENV-02-CAG-S` | Collecte de métaux lourds dissous | Nageur à cage de transport | L80 x D20, cage 25 µm | Thiols sur or ou chitosane | eau | 55.0 | 225 µm/s | Recherche active |
| `ENV-02-CAG-M` | Collecte de métaux lourds dissous | Nageur à cage de transport | L120 x D30, cage 40 µm | Thiols sur or ou chitosane | eau | 27.7 | 180 µm/s | Recherche active |
| `ENV-02-CAG-L` | Collecte de métaux lourds dissous | Nageur à cage de transport | L200 x D50, cage 70 µm | Thiols sur or ou chitosane | eau | 16.8 | 154 µm/s | Recherche active |
| `ENV-03-NAG-S` | Dégradation de polluants par photocatalyse | Nageur hélicoïdal | L60 x D15 µm | Couche de TiO2 activée par UV | eau | 60.0 | 252 µm/s | Démontré en laboratoire |
| `ENV-03-NAG-M` | Dégradation de polluants par photocatalyse | Nageur hélicoïdal | L100 x D30 µm | Couche de TiO2 activée par UV | eau | 60.0 | 428 µm/s | Démontré en laboratoire |
| `ENV-03-NAG-L` | Dégradation de polluants par photocatalyse | Nageur hélicoïdal | L200 x D50 µm | Couche de TiO2 activée par UV | eau | 46.0 | 562 µm/s | Démontré en laboratoire |
| `ENV-04-BRO-S` | Récupération de micro-gouttes d'huile | Rouleau-brosse | L100 x D40 µm | Surface oléophile | eau | 5.0 | 471 µm/s | Recherche active |
| `ENV-04-BRO-M` | Récupération de micro-gouttes d'huile | Rouleau-brosse | L150 x D60 µm | Surface oléophile | eau | 5.0 | 707 µm/s | Recherche active |
| `ENV-04-BRO-L` | Récupération de micro-gouttes d'huile | Rouleau-brosse | L300 x D120 µm | Surface oléophile | eau | 5.0 | 1.41e+03 µm/s | Recherche active |
| `ENV-05-CAG-S` | Échantillonnage de bactéries dans l'eau | Nageur à cage de transport | L80 x D20, cage 25 µm | Anticorps de capture | eau | 55.0 | 225 µm/s | Recherche active |
| `ENV-05-CAG-M` | Échantillonnage de bactéries dans l'eau | Nageur à cage de transport | L120 x D30, cage 40 µm | Anticorps de capture | eau | 27.7 | 180 µm/s | Recherche active |
| `ENV-05-CAG-L` | Échantillonnage de bactéries dans l'eau | Nageur à cage de transport | L200 x D50, cage 70 µm | Anticorps de capture | eau | 16.8 | 154 µm/s | Recherche active |
| `ENV-06-MIL-S` | Surveillance d'aquarium et d'hydroponie | Millirobot à aimant | L8 x D3, aimant 2x1 mm | Aucune | glycérine | 5.0 | 1.63 mm/s | Concept à valider |
| `ENV-06-MIL-M` | Surveillance d'aquarium et d'hydroponie | Millirobot à aimant | L12 x D4, aimant 3x1.5 mm | Aucune | glycérine | 5.0 | 2.91 mm/s | Concept à valider |
| `ENV-06-MIL-L` | Surveillance d'aquarium et d'hydroponie | Millirobot à aimant | L20 x D6, aimant 5x2 mm | Aucune | glycérine | 5.0 | 4.18 mm/s | Concept à valider |

## Agriculture

| Identifiant | Usage | Architecture | Dimensions | Fonctionnalisation | Liquide | Fréquence (Hz) | Vitesse simulée | Maturité |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `AGR-01-CAG-S` | Apport de nutriments à des cultures végétales in vitro | Nageur à cage de transport | L80 x D20, cage 25 µm | Gel nutritif | eau | 55.0 | 225 µm/s | Concept à valider |
| `AGR-01-CAG-M` | Apport de nutriments à des cultures végétales in vitro | Nageur à cage de transport | L120 x D30, cage 40 µm | Gel nutritif | eau | 27.7 | 180 µm/s | Concept à valider |
| `AGR-01-CAG-L` | Apport de nutriments à des cultures végétales in vitro | Nageur à cage de transport | L200 x D50, cage 70 µm | Gel nutritif | eau | 16.8 | 154 µm/s | Concept à valider |
| `AGR-02-MIL-S` | Inspection de racines en hydroponie | Millirobot à aimant | L8 x D3, aimant 2x1 mm | Aucune | glycérine | 5.0 | 1.63 mm/s | Concept à valider |
| `AGR-02-MIL-M` | Inspection de racines en hydroponie | Millirobot à aimant | L12 x D4, aimant 3x1.5 mm | Aucune | glycérine | 5.0 | 2.91 mm/s | Concept à valider |
| `AGR-02-MIL-L` | Inspection de racines en hydroponie | Millirobot à aimant | L20 x D6, aimant 5x2 mm | Aucune | glycérine | 5.0 | 4.18 mm/s | Concept à valider |
| `AGR-03-FOU-S` | Tri de graines et de spores en laboratoire | Nageur à fourche | L80 x D20, fourche 12 µm | Aucune | eau | 60.0 | 270 µm/s | Concept à valider |
| `AGR-03-FOU-M` | Tri de graines et de spores en laboratoire | Nageur à fourche | L120 x D30, fourche 20 µm | Aucune | eau | 54.1 | 393 µm/s | Concept à valider |
| `AGR-03-FOU-L` | Tri de graines et de spores en laboratoire | Nageur à fourche | L200 x D50, fourche 40 µm | Aucune | eau | 29.4 | 293 µm/s | Concept à valider |
| `AGR-04-CAG-S` | Détection de pathogènes dans des échantillons de sol | Nageur à cage de transport | L80 x D20, cage 25 µm | Anticorps ou ADN de capture | eau | 55.0 | 225 µm/s | Recherche active |
| `AGR-04-CAG-M` | Détection de pathogènes dans des échantillons de sol | Nageur à cage de transport | L120 x D30, cage 40 µm | Anticorps ou ADN de capture | eau | 27.7 | 180 µm/s | Recherche active |
| `AGR-04-CAG-L` | Détection de pathogènes dans des échantillons de sol | Nageur à cage de transport | L200 x D50, cage 70 µm | Anticorps ou ADN de capture | eau | 16.8 | 154 µm/s | Recherche active |

## Alimentation

| Identifiant | Usage | Architecture | Dimensions | Fonctionnalisation | Liquide | Fréquence (Hz) | Vitesse simulée | Maturité |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `ALI-01-NAG-S` | Détection de contaminants dans les liquides alimentaires | Nageur hélicoïdal | L60 x D15 µm | Récepteurs spécifiques + fluorescence | eau | 60.0 | 252 µm/s | Recherche active |
| `ALI-01-NAG-M` | Détection de contaminants dans les liquides alimentaires | Nageur hélicoïdal | L100 x D30 µm | Récepteurs spécifiques + fluorescence | eau | 60.0 | 428 µm/s | Recherche active |
| `ALI-01-NAG-L` | Détection de contaminants dans les liquides alimentaires | Nageur hélicoïdal | L200 x D50 µm | Récepteurs spécifiques + fluorescence | eau | 46.0 | 562 µm/s | Recherche active |
| `ALI-02-NAG-S` | Mélange d'émulsions en micro-volumes | Nageur hélicoïdal | L60 x D15 µm | Aucune | eau | 60.0 | 252 µm/s | Recherche active |
| `ALI-02-NAG-M` | Mélange d'émulsions en micro-volumes | Nageur hélicoïdal | L100 x D30 µm | Aucune | eau | 60.0 | 428 µm/s | Recherche active |
| `ALI-02-NAG-L` | Mélange d'émulsions en micro-volumes | Nageur hélicoïdal | L200 x D50 µm | Aucune | eau | 46.0 | 562 µm/s | Recherche active |
| `ALI-03-CAG-S` | Contrôle de fermentation (échantillonnage de levures) | Nageur à cage de transport | L80 x D20, cage 25 µm | Aucune | eau | 55.0 | 225 µm/s | Concept à valider |
| `ALI-03-CAG-M` | Contrôle de fermentation (échantillonnage de levures) | Nageur à cage de transport | L120 x D30, cage 40 µm | Aucune | eau | 27.7 | 180 µm/s | Concept à valider |
| `ALI-03-CAG-L` | Contrôle de fermentation (échantillonnage de levures) | Nageur à cage de transport | L200 x D50, cage 70 µm | Aucune | eau | 16.8 | 154 µm/s | Concept à valider |

## Santé (préclinique)

| Identifiant | Usage | Architecture | Dimensions | Fonctionnalisation | Liquide | Fréquence (Hz) | Vitesse simulée | Maturité |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `SAN-01-CAG-S` | Livraison ciblée de médicament sur modèle in vitro | Nageur à cage de transport | L80 x D20, cage 25 µm | Médicament dans un hydrogel | eau | 55.0 | 225 µm/s | Recherche active |
| `SAN-01-CAG-M` | Livraison ciblée de médicament sur modèle in vitro | Nageur à cage de transport | L120 x D30, cage 40 µm | Médicament dans un hydrogel | eau | 27.7 | 180 µm/s | Recherche active |
| `SAN-01-CAG-L` | Livraison ciblée de médicament sur modèle in vitro | Nageur à cage de transport | L200 x D50, cage 70 µm | Médicament dans un hydrogel | eau | 16.8 | 154 µm/s | Recherche active |
| `SAN-01-ADN-S` | Livraison ciblée de médicament sur modèle in vitro | Nanorobot origami ADN | 40 nm | Médicament dans un hydrogel |  |  |  | Recherche active |
| `SAN-01-ADN-M` | Livraison ciblée de médicament sur modèle in vitro | Nanorobot origami ADN | 60 nm | Médicament dans un hydrogel |  |  |  | Recherche active |
| `SAN-01-ADN-L` | Livraison ciblée de médicament sur modèle in vitro | Nanorobot origami ADN | 100 nm | Médicament dans un hydrogel |  |  |  | Recherche active |
| `SAN-02-CAG-S` | Transport de cellules pour l'ingénierie tissulaire | Nageur à cage de transport | L80 x D20, cage 25 µm | Surface adhésive pour cellules | eau | 55.0 | 225 µm/s | Démontré en laboratoire |
| `SAN-02-CAG-M` | Transport de cellules pour l'ingénierie tissulaire | Nageur à cage de transport | L120 x D30, cage 40 µm | Surface adhésive pour cellules | eau | 27.7 | 180 µm/s | Démontré en laboratoire |
| `SAN-02-CAG-L` | Transport de cellules pour l'ingénierie tissulaire | Nageur à cage de transport | L200 x D50, cage 70 µm | Surface adhésive pour cellules | eau | 16.8 | 154 µm/s | Démontré en laboratoire |
| `SAN-03-NAG-S` | Débouchage de micro-caillots sur modèle | Nageur hélicoïdal | L60 x D15 µm | Revêtement Ti biocompatible | eau | 60.0 | 252 µm/s | Recherche active |
| `SAN-03-NAG-M` | Débouchage de micro-caillots sur modèle | Nageur hélicoïdal | L100 x D30 µm | Revêtement Ti biocompatible | eau | 60.0 | 428 µm/s | Recherche active |
| `SAN-03-NAG-L` | Débouchage de micro-caillots sur modèle | Nageur hélicoïdal | L200 x D50 µm | Revêtement Ti biocompatible | eau | 46.0 | 562 µm/s | Recherche active |
| `SAN-04-FOU-S` | Prélèvement de cellules isolées | Nageur à fourche | L80 x D20, fourche 12 µm | Aucune | eau | 60.0 | 270 µm/s | Recherche active |
| `SAN-04-FOU-M` | Prélèvement de cellules isolées | Nageur à fourche | L120 x D30, fourche 20 µm | Aucune | eau | 54.1 | 393 µm/s | Recherche active |
| `SAN-04-FOU-L` | Prélèvement de cellules isolées | Nageur à fourche | L200 x D50, fourche 40 µm | Aucune | eau | 29.4 | 293 µm/s | Recherche active |
| `SAN-05-CAG-S` | Capture de cellules tumorales circulantes in vitro | Nageur à cage de transport | L80 x D20, cage 25 µm | Anticorps anti-EpCAM | eau | 55.0 | 225 µm/s | Recherche active |
| `SAN-05-CAG-M` | Capture de cellules tumorales circulantes in vitro | Nageur à cage de transport | L120 x D30, cage 40 µm | Anticorps anti-EpCAM | eau | 27.7 | 180 µm/s | Recherche active |
| `SAN-05-CAG-L` | Capture de cellules tumorales circulantes in vitro | Nageur à cage de transport | L200 x D50, cage 70 µm | Anticorps anti-EpCAM | eau | 16.8 | 154 µm/s | Recherche active |
| `SAN-06-NAG-S` | Hyperthermie magnétique ciblée sur culture | Nageur hélicoïdal | L60 x D15 µm | Particules d'oxyde de fer | eau | 60.0 | 252 µm/s | Recherche active |
| `SAN-06-NAG-M` | Hyperthermie magnétique ciblée sur culture | Nageur hélicoïdal | L100 x D30 µm | Particules d'oxyde de fer | eau | 60.0 | 428 µm/s | Recherche active |
| `SAN-06-NAG-L` | Hyperthermie magnétique ciblée sur culture | Nageur hélicoïdal | L200 x D50 µm | Particules d'oxyde de fer | eau | 46.0 | 562 µm/s | Recherche active |
| `SAN-07-BRO-S` | Nettoyage de canaux dentaires sur dent modèle | Rouleau-brosse | L100 x D40 µm | Aucune | eau | 5.0 | 471 µm/s | Concept à valider |
| `SAN-07-BRO-M` | Nettoyage de canaux dentaires sur dent modèle | Rouleau-brosse | L150 x D60 µm | Aucune | eau | 5.0 | 707 µm/s | Concept à valider |
| `SAN-07-BRO-L` | Nettoyage de canaux dentaires sur dent modèle | Rouleau-brosse | L300 x D120 µm | Aucune | eau | 5.0 | 1.41e+03 µm/s | Concept à valider |
| `SAN-08-NAG-S` | Livraison de médicament dans un modèle d'œil | Nageur hélicoïdal | L60 x D15 µm | Revêtement glissant (PEG) | eau | 60.0 | 252 µm/s | Recherche active |
| `SAN-08-NAG-M` | Livraison de médicament dans un modèle d'œil | Nageur hélicoïdal | L100 x D30 µm | Revêtement glissant (PEG) | eau | 60.0 | 428 µm/s | Recherche active |
| `SAN-08-NAG-L` | Livraison de médicament dans un modèle d'œil | Nageur hélicoïdal | L200 x D50 µm | Revêtement glissant (PEG) | eau | 46.0 | 562 µm/s | Recherche active |
| `SAN-09-ADN-S` | Ouverture conditionnelle d'une cage en présence d'une cible | Nanorobot origami ADN | 40 nm | Aptamères verrous |  |  |  | Démontré en laboratoire |
| `SAN-09-ADN-M` | Ouverture conditionnelle d'une cage en présence d'une cible | Nanorobot origami ADN | 60 nm | Aptamères verrous |  |  |  | Démontré en laboratoire |
| `SAN-09-ADN-L` | Ouverture conditionnelle d'une cage en présence d'une cible | Nanorobot origami ADN | 100 nm | Aptamères verrous |  |  |  | Démontré en laboratoire |

## Pharmacie

| Identifiant | Usage | Architecture | Dimensions | Fonctionnalisation | Liquide | Fréquence (Hz) | Vitesse simulée | Maturité |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `PHA-01-NAG-S` | Criblage de médicaments avec agitation par puits | Nageur hélicoïdal | L60 x D15 µm | Aucune | eau | 60.0 | 252 µm/s | Concept à valider |
| `PHA-01-NAG-M` | Criblage de médicaments avec agitation par puits | Nageur hélicoïdal | L100 x D30 µm | Aucune | eau | 60.0 | 428 µm/s | Concept à valider |
| `PHA-01-NAG-L` | Criblage de médicaments avec agitation par puits | Nageur hélicoïdal | L200 x D50 µm | Aucune | eau | 46.0 | 562 µm/s | Concept à valider |
| `PHA-02-NAG-S` | Tests de dissolution contrôlée | Nageur hélicoïdal | L60 x D15 µm | Aucune | eau | 60.0 | 252 µm/s | Concept à valider |
| `PHA-02-NAG-M` | Tests de dissolution contrôlée | Nageur hélicoïdal | L100 x D30 µm | Aucune | eau | 60.0 | 428 µm/s | Concept à valider |
| `PHA-02-NAG-L` | Tests de dissolution contrôlée | Nageur hélicoïdal | L200 x D50 µm | Aucune | eau | 46.0 | 562 µm/s | Concept à valider |

## Recherche et biologie

| Identifiant | Usage | Architecture | Dimensions | Fonctionnalisation | Liquide | Fréquence (Hz) | Vitesse simulée | Maturité |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `REC-01-FOU-S` | Manipulation de cellules individuelles | Nageur à fourche | L80 x D20, fourche 12 µm | Aucune | eau | 60.0 | 270 µm/s | Démontré en laboratoire |
| `REC-01-FOU-M` | Manipulation de cellules individuelles | Nageur à fourche | L120 x D30, fourche 20 µm | Aucune | eau | 54.1 | 393 µm/s | Démontré en laboratoire |
| `REC-01-FOU-L` | Manipulation de cellules individuelles | Nageur à fourche | L200 x D50, fourche 40 µm | Aucune | eau | 29.4 | 293 µm/s | Démontré en laboratoire |
| `REC-01-OPT-S` | Manipulation de cellules individuelles | Disque optique poussé par la lumière | D1.0 µm | Aucune |  |  |  | Démontré en laboratoire |
| `REC-01-OPT-M` | Manipulation de cellules individuelles | Disque optique poussé par la lumière | D1.5 µm | Aucune |  |  |  | Démontré en laboratoire |
| `REC-01-OPT-L` | Manipulation de cellules individuelles | Disque optique poussé par la lumière | D3.0 µm | Aucune |  |  |  | Démontré en laboratoire |
| `REC-02-NAG-S` | Mesure de viscosité locale | Nageur hélicoïdal | L60 x D15 µm | Aucune | eau | 60.0 | 252 µm/s | Démontré en laboratoire |
| `REC-02-NAG-M` | Mesure de viscosité locale | Nageur hélicoïdal | L100 x D30 µm | Aucune | eau | 60.0 | 428 µm/s | Démontré en laboratoire |
| `REC-02-NAG-L` | Mesure de viscosité locale | Nageur hélicoïdal | L200 x D50 µm | Aucune | eau | 46.0 | 562 µm/s | Démontré en laboratoire |
| `REC-03-NAG-S` | Étude du mucus et des biofilms | Nageur hélicoïdal | L60 x D15 µm | Aucune | eau | 60.0 | 252 µm/s | Recherche active |
| `REC-03-NAG-M` | Étude du mucus et des biofilms | Nageur hélicoïdal | L100 x D30 µm | Aucune | eau | 60.0 | 428 µm/s | Recherche active |
| `REC-03-NAG-L` | Étude du mucus et des biofilms | Nageur hélicoïdal | L200 x D50 µm | Aucune | eau | 46.0 | 562 µm/s | Recherche active |
| `REC-04-NAG-S` | Modèle de nage bactérienne à bas Reynolds | Nageur hélicoïdal | L60 x D15 µm | Aucune | eau | 60.0 | 252 µm/s | Démontré en laboratoire |
| `REC-04-NAG-M` | Modèle de nage bactérienne à bas Reynolds | Nageur hélicoïdal | L100 x D30 µm | Aucune | eau | 60.0 | 428 µm/s | Démontré en laboratoire |
| `REC-04-NAG-L` | Modèle de nage bactérienne à bas Reynolds | Nageur hélicoïdal | L200 x D50 µm | Aucune | eau | 46.0 | 562 µm/s | Démontré en laboratoire |
| `REC-04-MIL-S` | Modèle de nage bactérienne à bas Reynolds | Millirobot à aimant | L8 x D3, aimant 2x1 mm | Aucune | glycérine | 5.0 | 1.63 mm/s | Démontré en laboratoire |
| `REC-04-MIL-M` | Modèle de nage bactérienne à bas Reynolds | Millirobot à aimant | L12 x D4, aimant 3x1.5 mm | Aucune | glycérine | 5.0 | 2.91 mm/s | Démontré en laboratoire |
| `REC-04-MIL-L` | Modèle de nage bactérienne à bas Reynolds | Millirobot à aimant | L20 x D6, aimant 5x2 mm | Aucune | glycérine | 5.0 | 4.18 mm/s | Démontré en laboratoire |
| `REC-05-ADN-S` | Positionnement de nanoparticules au nanomètre près | Nanorobot origami ADN | 40 nm | Brins de capture |  |  |  | Démontré en laboratoire |
| `REC-05-ADN-M` | Positionnement de nanoparticules au nanomètre près | Nanorobot origami ADN | 60 nm | Brins de capture |  |  |  | Démontré en laboratoire |
| `REC-05-ADN-L` | Positionnement de nanoparticules au nanomètre près | Nanorobot origami ADN | 100 nm | Brins de capture |  |  |  | Démontré en laboratoire |
| `REC-06-OPT-S` | Piégeage de bactéries par la lumière | Disque optique poussé par la lumière | D1.0 µm | Aucune |  |  |  | Démontré en laboratoire |
| `REC-06-OPT-M` | Piégeage de bactéries par la lumière | Disque optique poussé par la lumière | D1.5 µm | Aucune |  |  |  | Démontré en laboratoire |
| `REC-06-OPT-L` | Piégeage de bactéries par la lumière | Disque optique poussé par la lumière | D3.0 µm | Aucune |  |  |  | Démontré en laboratoire |

## Chimie

| Identifiant | Usage | Architecture | Dimensions | Fonctionnalisation | Liquide | Fréquence (Hz) | Vitesse simulée | Maturité |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `CHI-01-NAG-S` | Micro-agitateur pour gouttes et micro-puits | Nageur hélicoïdal | L60 x D15 µm | Aucune | eau | 60.0 | 252 µm/s | Démontré en laboratoire |
| `CHI-01-NAG-M` | Micro-agitateur pour gouttes et micro-puits | Nageur hélicoïdal | L100 x D30 µm | Aucune | eau | 60.0 | 428 µm/s | Démontré en laboratoire |
| `CHI-01-NAG-L` | Micro-agitateur pour gouttes et micro-puits | Nageur hélicoïdal | L200 x D50 µm | Aucune | eau | 46.0 | 562 µm/s | Démontré en laboratoire |
| `CHI-02-NAG-S` | Catalyse mobile en micro-réacteur | Nageur hélicoïdal | L60 x D15 µm | Platine ou palladium | eau | 60.0 | 252 µm/s | Recherche active |
| `CHI-02-NAG-M` | Catalyse mobile en micro-réacteur | Nageur hélicoïdal | L100 x D30 µm | Platine ou palladium | eau | 60.0 | 428 µm/s | Recherche active |
| `CHI-02-NAG-L` | Catalyse mobile en micro-réacteur | Nageur hélicoïdal | L200 x D50 µm | Platine ou palladium | eau | 46.0 | 562 µm/s | Recherche active |
| `CHI-02-CAG-S` | Catalyse mobile en micro-réacteur | Nageur à cage de transport | L80 x D20, cage 25 µm | Platine ou palladium | eau | 55.0 | 225 µm/s | Recherche active |
| `CHI-02-CAG-M` | Catalyse mobile en micro-réacteur | Nageur à cage de transport | L120 x D30, cage 40 µm | Platine ou palladium | eau | 27.7 | 180 µm/s | Recherche active |
| `CHI-02-CAG-L` | Catalyse mobile en micro-réacteur | Nageur à cage de transport | L200 x D50, cage 70 µm | Platine ou palladium | eau | 16.8 | 154 µm/s | Recherche active |

## Matériaux et construction

| Identifiant | Usage | Architecture | Dimensions | Fonctionnalisation | Liquide | Fréquence (Hz) | Vitesse simulée | Maturité |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `MAT-01-CAG-S` | Réparation de micro-fissures par apport de résine | Nageur à cage de transport | L80 x D20, cage 25 µm | Résine de réparation encapsulée | eau | 55.0 | 225 µm/s | Recherche active |
| `MAT-01-CAG-M` | Réparation de micro-fissures par apport de résine | Nageur à cage de transport | L120 x D30, cage 40 µm | Résine de réparation encapsulée | eau | 27.7 | 180 µm/s | Recherche active |
| `MAT-01-CAG-L` | Réparation de micro-fissures par apport de résine | Nageur à cage de transport | L200 x D50, cage 70 µm | Résine de réparation encapsulée | eau | 16.8 | 154 µm/s | Recherche active |
| `MAT-02-CUL-S` | Inspection de micro-porosités sur échantillons | Culbuteur (microtumbler) | 100 x 50 x 15 µm | Aucune | eau | 5.0 | 575 µm/s | Concept à valider |
| `MAT-02-CUL-M` | Inspection de micro-porosités sur échantillons | Culbuteur (microtumbler) | 200 x 100 x 30 µm | Aucune | eau | 5.0 | 1.15e+03 µm/s | Concept à valider |
| `MAT-02-CUL-L` | Inspection de micro-porosités sur échantillons | Culbuteur (microtumbler) | 400 x 200 x 50 µm | Aucune | eau | 5.0 | 2.25e+03 µm/s | Concept à valider |

## Textile

| Identifiant | Usage | Architecture | Dimensions | Fonctionnalisation | Liquide | Fréquence (Hz) | Vitesse simulée | Maturité |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `TEX-01-CUL-S` | Inspection et tri de fibres | Culbuteur (microtumbler) | 100 x 50 x 15 µm | Aucune | eau | 5.0 | 575 µm/s | Concept à valider |
| `TEX-01-CUL-M` | Inspection et tri de fibres | Culbuteur (microtumbler) | 200 x 100 x 30 µm | Aucune | eau | 5.0 | 1.15e+03 µm/s | Concept à valider |
| `TEX-01-CUL-L` | Inspection et tri de fibres | Culbuteur (microtumbler) | 400 x 200 x 50 µm | Aucune | eau | 5.0 | 2.25e+03 µm/s | Concept à valider |
| `TEX-01-FOU-S` | Inspection et tri de fibres | Nageur à fourche | L80 x D20, fourche 12 µm | Aucune | eau | 60.0 | 270 µm/s | Concept à valider |
| `TEX-01-FOU-M` | Inspection et tri de fibres | Nageur à fourche | L120 x D30, fourche 20 µm | Aucune | eau | 54.1 | 393 µm/s | Concept à valider |
| `TEX-01-FOU-L` | Inspection et tri de fibres | Nageur à fourche | L200 x D50, fourche 40 µm | Aucune | eau | 29.4 | 293 µm/s | Concept à valider |

## Cosmétique

| Identifiant | Usage | Architecture | Dimensions | Fonctionnalisation | Liquide | Fréquence (Hz) | Vitesse simulée | Maturité |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `COS-01-NAG-S` | Test de pénétration de crèmes sur peau artificielle | Nageur hélicoïdal | L60 x D15 µm | Marqueur fluorescent | eau | 60.0 | 252 µm/s | Concept à valider |
| `COS-01-NAG-M` | Test de pénétration de crèmes sur peau artificielle | Nageur hélicoïdal | L100 x D30 µm | Marqueur fluorescent | eau | 60.0 | 428 µm/s | Concept à valider |
| `COS-01-NAG-L` | Test de pénétration de crèmes sur peau artificielle | Nageur hélicoïdal | L200 x D50 µm | Marqueur fluorescent | eau | 46.0 | 562 µm/s | Concept à valider |

## Optique

| Identifiant | Usage | Architecture | Dimensions | Fonctionnalisation | Liquide | Fréquence (Hz) | Vitesse simulée | Maturité |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `OPQ-01-BRO-S` | Nettoyage de connecteurs de fibre optique | Rouleau-brosse | L100 x D40 µm | Aucune | eau | 5.0 | 471 µm/s | Concept à valider |
| `OPQ-01-BRO-M` | Nettoyage de connecteurs de fibre optique | Rouleau-brosse | L150 x D60 µm | Aucune | eau | 5.0 | 707 µm/s | Concept à valider |
| `OPQ-01-BRO-L` | Nettoyage de connecteurs de fibre optique | Rouleau-brosse | L300 x D120 µm | Aucune | eau | 5.0 | 1.41e+03 µm/s | Concept à valider |

## Métrologie

| Identifiant | Usage | Architecture | Dimensions | Fonctionnalisation | Liquide | Fréquence (Hz) | Vitesse simulée | Maturité |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `MET-01-CUL-S` | Cartographie de champ magnétique (le robot sert de sonde) | Culbuteur (microtumbler) | 100 x 50 x 15 µm | Aucune | eau | 5.0 | 575 µm/s | Recherche active |
| `MET-01-CUL-M` | Cartographie de champ magnétique (le robot sert de sonde) | Culbuteur (microtumbler) | 200 x 100 x 30 µm | Aucune | eau | 5.0 | 1.15e+03 µm/s | Recherche active |
| `MET-01-CUL-L` | Cartographie de champ magnétique (le robot sert de sonde) | Culbuteur (microtumbler) | 400 x 200 x 50 µm | Aucune | eau | 5.0 | 2.25e+03 µm/s | Recherche active |
| `MET-02-NAG-S` | Sonde de température locale | Nageur hélicoïdal | L60 x D15 µm | Marqueur thermosensible | eau | 60.0 | 252 µm/s | Recherche active |
| `MET-02-NAG-M` | Sonde de température locale | Nageur hélicoïdal | L100 x D30 µm | Marqueur thermosensible | eau | 60.0 | 428 µm/s | Recherche active |
| `MET-02-NAG-L` | Sonde de température locale | Nageur hélicoïdal | L200 x D50 µm | Marqueur thermosensible | eau | 46.0 | 562 µm/s | Recherche active |

## Patrimoine

| Identifiant | Usage | Architecture | Dimensions | Fonctionnalisation | Liquide | Fréquence (Hz) | Vitesse simulée | Maturité |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `PAT-01-BRO-S` | Nettoyage de micro-cavités d'objets fragiles | Rouleau-brosse | L100 x D40 µm | Poils souples (IP-PDMS) | eau | 5.0 | 471 µm/s | Concept à valider |
| `PAT-01-BRO-M` | Nettoyage de micro-cavités d'objets fragiles | Rouleau-brosse | L150 x D60 µm | Poils souples (IP-PDMS) | eau | 5.0 | 707 µm/s | Concept à valider |
| `PAT-01-BRO-L` | Nettoyage de micro-cavités d'objets fragiles | Rouleau-brosse | L300 x D120 µm | Poils souples (IP-PDMS) | eau | 5.0 | 1.41e+03 µm/s | Concept à valider |
| `PAT-01-MIL-S` | Nettoyage de micro-cavités d'objets fragiles | Millirobot à aimant | L8 x D3, aimant 2x1 mm | Poils souples (IP-PDMS) | glycérine | 5.0 | 1.63 mm/s | Concept à valider |
| `PAT-01-MIL-M` | Nettoyage de micro-cavités d'objets fragiles | Millirobot à aimant | L12 x D4, aimant 3x1.5 mm | Poils souples (IP-PDMS) | glycérine | 5.0 | 2.91 mm/s | Concept à valider |
| `PAT-01-MIL-L` | Nettoyage de micro-cavités d'objets fragiles | Millirobot à aimant | L20 x D6, aimant 5x2 mm | Poils souples (IP-PDMS) | glycérine | 5.0 | 4.18 mm/s | Concept à valider |

## Espace

| Identifiant | Usage | Architecture | Dimensions | Fonctionnalisation | Liquide | Fréquence (Hz) | Vitesse simulée | Maturité |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `ESP-01-MIL-S` | Manipulation d'échantillons en microgravité | Millirobot à aimant | L8 x D3, aimant 2x1 mm | Aucune | glycérine | 5.0 | 1.63 mm/s | Concept à valider |
| `ESP-01-MIL-M` | Manipulation d'échantillons en microgravité | Millirobot à aimant | L12 x D4, aimant 3x1.5 mm | Aucune | glycérine | 5.0 | 2.91 mm/s | Concept à valider |
| `ESP-01-MIL-L` | Manipulation d'échantillons en microgravité | Millirobot à aimant | L20 x D6, aimant 5x2 mm | Aucune | glycérine | 5.0 | 4.18 mm/s | Concept à valider |
| `ESP-01-FOU-S` | Manipulation d'échantillons en microgravité | Nageur à fourche | L80 x D20, fourche 12 µm | Aucune | eau | 60.0 | 270 µm/s | Concept à valider |
| `ESP-01-FOU-M` | Manipulation d'échantillons en microgravité | Nageur à fourche | L120 x D30, fourche 20 µm | Aucune | eau | 54.1 | 393 µm/s | Concept à valider |
| `ESP-01-FOU-L` | Manipulation d'échantillons en microgravité | Nageur à fourche | L200 x D50, fourche 40 µm | Aucune | eau | 29.4 | 293 µm/s | Concept à valider |

## Éducation

| Identifiant | Usage | Architecture | Dimensions | Fonctionnalisation | Liquide | Fréquence (Hz) | Vitesse simulée | Maturité |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `EDU-01-MIL-S` | Kit de démonstration de nage magnétique | Millirobot à aimant | L8 x D3, aimant 2x1 mm | Aucune | glycérine | 5.0 | 1.63 mm/s | Démontré en laboratoire |
| `EDU-01-MIL-M` | Kit de démonstration de nage magnétique | Millirobot à aimant | L12 x D4, aimant 3x1.5 mm | Aucune | glycérine | 5.0 | 2.91 mm/s | Démontré en laboratoire |
| `EDU-01-MIL-L` | Kit de démonstration de nage magnétique | Millirobot à aimant | L20 x D6, aimant 5x2 mm | Aucune | glycérine | 5.0 | 4.18 mm/s | Démontré en laboratoire |
| `EDU-02-MIL-S` | Course de robots magnétiques en classe | Millirobot à aimant | L8 x D3, aimant 2x1 mm | Aucune | glycérine | 5.0 | 1.63 mm/s | Démontré en laboratoire |
| `EDU-02-MIL-M` | Course de robots magnétiques en classe | Millirobot à aimant | L12 x D4, aimant 3x1.5 mm | Aucune | glycérine | 5.0 | 2.91 mm/s | Démontré en laboratoire |
| `EDU-02-MIL-L` | Course de robots magnétiques en classe | Millirobot à aimant | L20 x D6, aimant 5x2 mm | Aucune | glycérine | 5.0 | 4.18 mm/s | Démontré en laboratoire |
| `EDU-03-MIL-S` | Labyrinthe magnétique et initiation au pilotage | Millirobot à aimant | L8 x D3, aimant 2x1 mm | Aucune | glycérine | 5.0 | 1.63 mm/s | Démontré en laboratoire |
| `EDU-03-MIL-M` | Labyrinthe magnétique et initiation au pilotage | Millirobot à aimant | L12 x D4, aimant 3x1.5 mm | Aucune | glycérine | 5.0 | 2.91 mm/s | Démontré en laboratoire |
| `EDU-03-MIL-L` | Labyrinthe magnétique et initiation au pilotage | Millirobot à aimant | L20 x D6, aimant 5x2 mm | Aucune | glycérine | 5.0 | 4.18 mm/s | Démontré en laboratoire |

## Art et design

| Identifiant | Usage | Architecture | Dimensions | Fonctionnalisation | Liquide | Fréquence (Hz) | Vitesse simulée | Maturité |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `ART-01-NAG-S` | Micro-sculptures animées sous microscope | Nageur hélicoïdal | L60 x D15 µm | Aucune | eau | 60.0 | 252 µm/s | Concept à valider |
| `ART-01-NAG-M` | Micro-sculptures animées sous microscope | Nageur hélicoïdal | L100 x D30 µm | Aucune | eau | 60.0 | 428 µm/s | Concept à valider |
| `ART-01-NAG-L` | Micro-sculptures animées sous microscope | Nageur hélicoïdal | L200 x D50 µm | Aucune | eau | 46.0 | 562 µm/s | Concept à valider |
| `ART-01-CUL-S` | Micro-sculptures animées sous microscope | Culbuteur (microtumbler) | 100 x 50 x 15 µm | Aucune | eau | 5.0 | 575 µm/s | Concept à valider |
| `ART-01-CUL-M` | Micro-sculptures animées sous microscope | Culbuteur (microtumbler) | 200 x 100 x 30 µm | Aucune | eau | 5.0 | 1.15e+03 µm/s | Concept à valider |
| `ART-01-CUL-L` | Micro-sculptures animées sous microscope | Culbuteur (microtumbler) | 400 x 200 x 50 µm | Aucune | eau | 5.0 | 2.25e+03 µm/s | Concept à valider |
| `ART-02-CAG-S` | Dessin par dépôt de pigments | Nageur à cage de transport | L80 x D20, cage 25 µm | Pigment en gel | eau | 55.0 | 225 µm/s | Concept à valider |
| `ART-02-CAG-M` | Dessin par dépôt de pigments | Nageur à cage de transport | L120 x D30, cage 40 µm | Pigment en gel | eau | 27.7 | 180 µm/s | Concept à valider |
| `ART-02-CAG-L` | Dessin par dépôt de pigments | Nageur à cage de transport | L200 x D50, cage 70 µm | Pigment en gel | eau | 16.8 | 154 µm/s | Concept à valider |
