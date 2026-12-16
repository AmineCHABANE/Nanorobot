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
| Z | GPIO 12 | GPIO 13 |

R_EN et L_EN des trois modules : GPIO 33. Arrêt d'urgence : GPIO 32 vers GND. Masse commune entre l'ESP32 et les modules.
