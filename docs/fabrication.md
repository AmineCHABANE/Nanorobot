# Fabrication d'Hélice v1

Guide complet (sources 2026, comparaison des méthodes) : https://claude.ai/artifact/WTj4tcD3jvWfFZMEna5ZFJ

1. Vérifier le STL (PrusaSlicer, MeshLab), échelle en µm.
2. Matrice de dose 5 x 5 : 30 à 50 mW, objectif 25x, résine IP-S, 100 000 µm/s.
3. Lot de 10 x 10 robots espacés de 150 µm : `python3 scripts/helice.py lot.stl --matrice 10`.
4. Développement : PGMEA puis isopropanol.
5. Dépôt : Ni 100 à 150 nm puis Ti 10 à 20 nm sans casser le vide.
6. Aimantation perpendiculaire à l'axe (aimant d'environ 0,5 à 1 T).
7. Libération dans de l'eau + 0,1 % Tween 20.
8. Test sous bobines : `B 5`, `F 1`, `ON`, puis monter de 1 Hz en 1 Hz et noter la fréquence de décrochage.

9. Recaler la simulation : noter « fréquence;vitesse » dans un CSV puis `python3 scripts/recalage.py mesures.csv --robot FAB-07-NAG-M --champ 5`.

Les valeurs non sourcées sont des points de départ à confirmer par la matrice de dose.
