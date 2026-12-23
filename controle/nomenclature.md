# Nomenclature du pilote magnétique 3 axes

Prix indicatifs relevés de mémoire (décembre 2026), à vérifier chez le fournisseur.

| Qté | Pièce | Rôle | Prix unitaire estimé |
| --- | --- | --- | --- |
| 1 | Carte ESP32 DevKit | Génère les trois courants sinusoïdaux | 8 € |
| 3 | Module pont en H BTS7960 (IBT-2) | Alimente chaque paire de bobines | 8 € |
| 6 | Bobine : 222 spires de fil émaillé 0,8 mm, rayon moyen 30 mm | Paires de Helmholtz X, Y, Z | 8 € de cuivre |
| 6 | Support de bobine imprimé en PLA ou PETG | Mandrin | 1 € |
| 1 | Alimentation 12 V, 10 A | Puissance | 22 € |
| 1 | Bouton d'arrêt d'urgence (contact NO vers GND) | Sécurité | 4 € |
| 1 | Microscope USB x50-x200 | Observation | 30 € |
| 1 | Gaussmètre (ou capteur à effet Hall SS49E + ESP32) | Calibration | 3 à 60 € |

Total estimé : 130 à 190 €.

Dimensionnement : `python3 controle/calcul/bobines_helmholtz.py --champ 10 --rayon 30` (fil 0,8 mm : 222 spires, 1,5 A, 4,8 V, 6,5 W par paire).
Les bobines d'une paire sont espacées de la valeur du rayon (30 mm). Pour imbriquer trois paires, prendre des rayons de 30, 38 et 46 mm et relancer le calcul pour chacune.

## Câblage (ESP32 vers BTS7960)

| Axe | RPWM | LPWM |
| --- | --- | --- |
| X | GPIO 25 | GPIO 26 |
| Y | GPIO 27 | GPIO 14 |
| Z | GPIO 18 | GPIO 19 |

R_EN et L_EN des trois modules : GPIO 33, avec une résistance de rappel de 10 kΩ vers GND (les ponts restent coupés pendant le démarrage ou si l'ESP32 plante). Masse commune entre l'ESP32 et les modules.

Le GPIO 12 n'est plus utilisé (v0.6) : c'est une broche de démarrage de l'ESP32, tirée au niveau haut par le module elle peut empêcher la carte de démarrer.

### Kit gradient (facultatif, mode `GRAD`)

Pour tirer un robot en ligne droite (patineur GER, robots NU-1), les deux bobines des paires X et Y
sont commandées séparément : courants opposés = gradient, partie commune = champ d'orientation.

| Qté | Pièce | Rôle | Prix unitaire estimé |
| --- | --- | --- | --- |
| 2 | Module pont en H BTS7960 (IBT-2) supplémentaire | 2e bobine de X et de Y | 8 € |

Câblage : défaire la mise en série des deux bobines de X et de Y ; la 1re bobine reste sur son module,
la 2e va sur le nouveau. Bien respecter le même sens de bobinage que dans la paire de Helmholtz.

| Bobine | RPWM | LPWM |
| --- | --- | --- |
| X, 2e bobine | GPIO 16 | GPIO 17 |
| Y, 2e bobine | GPIO 23 | GPIO 13 |

R_EN/L_EN des nouveaux modules sur la même ligne EN (GPIO 33, arrêt d'urgence en série). Compiler le
firmware avec `KIT_GRADIENT` à 1 (en tête de `champ_tournant_main.cpp`). Gradient attendu : 0,40 T/m
à 1,5 A sur la paire X (`python3 scripts/gradient.py`) ; un millirobot MIL-M traverse 30 mm de glycérine
en environ 2 s à 50 %. Sans le kit, `GRAD` est refusé. Le réglage descend à 0,1 % (un pas du PWM) :
le patineur d'interface GER, qui glisse sur l'eau presque sans frottement, se commande entre 1,5 et
11 % (`python3 scripts/patineur.py`).

### Arrêt d'urgence (double coupure)

Utiliser un bouton coup-de-poing à deux contacts :
- contact 1, normalement fermé, **en série dans la ligne EN** entre le GPIO 33 et les broches R_EN/L_EN : appuyer coupe les ponts même si le logiciel est bloqué ;
- contact 2, normalement ouvert, entre le GPIO 32 et GND : le firmware voit l'appui, coupe tout et l'écrit sur la liaison série.

Ajouter un fusible de 3 A sur l'alimentation de chaque module.

### Protections logicielles (v0.6)

Chien de garde matériel de 3 s, coupure après 10 min sans commande (STATUS ne compte pas), budget thermique par bobine (une bobine à 100 % en continu est coupée vers 8 min, en tenant compte de la calibration ; en champ tournant chaque bobine ne chauffe qu'à moitié ; ON refusé tant que la plus chaude n'a pas refroidi), refus des valeurs non finies, des lignes de plus de 64 caractères et des calibrations hors de 1 à 50 mT.
