# Résultats des missions NU-1 (simulation)

Généré par `python scripts/missions.py --svg humanite/resultats --rapport humanite/resultats/README.md`.
Chiffres simulés avec des taux de prise ESTIMÉS (humanite/outils.json), moyenne sur 50 tirages : ce sont des objectifs à vérifier sur le banc, pas des mesures.

Colonne « outil 2 fois moins fiable » : même mission avec des taux de prise divisés par deux.

| Mission | Besoin | Outil | Vitesse (mm/s) | Réussite moyenne | Réussite (pire 10 %) | Outil 2 fois moins fiable | Durée médiane | Pauses | Dessin |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Agriculture : cartographier le pH d'un bac d'hydroponie | Cultiver hors-sol avec moins d'engrais et d'eau | porte-capteur | 16.1 | 100 % | 100 % | 100 % | 6.1 min | 0 | [svg](agri-hydroponie-ph.svg) |
| Agriculture : trier des billes de semences enrobées | Tester sols et semences sans gros équipement | pince | 13.8 | 98 % | 83 % | 78 % | 1.1 min | 0 | [svg](agri-tri-billes.svg) |
| Diagnostic à bas coût : analyser une eau en trois gouttes | Analyses d'eau là où il n'y a pas de laboratoire | godet | 11.5 | 99 % | 100 % | 82 % | 3.0 min | 0 | [svg](diag-eau-gouttes.svg) |
| Eau propre : ramasser des fragments de plastique au fond | Microplastiques dans l'eau douce | pince | 13.8 | 99 % | 92 % | 81 % | 2.1 min | 0 | [svg](eau-fragments-fond.svg) |
| Eau propre : rassembler des gouttes d'huile en surface | Pollution aux hydrocarbures | ecumoire | 11.5 | 92 % | 80 % | 61 % | 2.0 min | 0 | [svg](eau-huile-surface.svg) |
| Eau propre : le patineur ramasse les paillettes flottantes | Microplastiques flottants | ecumoire | 9.9 | 91 % | 75 % | 63 % | 0.9 min | 0 | [svg](eau-patineur-flottants.svg) |
| Eau propre : pousser les microbilles d'un sédiment avec la pelle | Microplastiques dans les sédiments | pelle | 16.1 | 98 % | 92 % | 76 % | 4.5 min | 0 | [svg](eau-sediment-pelle.svg) |
| Enseignement : défi du parcours chronométré | Former les ingénieurs de demain partout | aucun | 14.0 | 100 % | 100 % | 100 % | 0.3 min | 0 | [svg](edu-defi-parcours.svg) |
| Micro-fabrication : poser quatre micro-pièces sur une grille | Assembler des pièces trop petites pour les doigts | pince | 13.8 | 100 % | 100 % | 90 % | 0.7 min | 0 | [svg](fab-assemblage-grille.svg) |
| Laboratoire : homogénéiser un micro-bioréacteur d'algues | Recherche moins chère pour les petites équipes | agitateur | 18.4 | 100 % | 100 % | 100 % | 24.3 min | 0 | [svg](labo-bioreacteur-algues.svg) |
