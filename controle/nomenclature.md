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

### Arrêt d'urgence (double coupure)

Utiliser un bouton coup-de-poing à deux contacts :
- contact 1, normalement fermé, **en série dans la ligne EN** entre le GPIO 33 et les broches R_EN/L_EN : appuyer coupe les ponts même si le logiciel est bloqué ;
- contact 2, normalement ouvert, entre le GPIO 32 et GND : le firmware voit l'appui, coupe tout et l'écrit sur la liaison série.

Ajouter un fusible de 3 A sur l'alimentation de chaque module.

### Protections logicielles (v0.6)

Chien de garde matériel de 3 s, coupure après 10 min sans commande (STATUS ne compte pas), budget thermique par bobine (une bobine à 100 % en continu est coupée vers 8 min, en tenant compte de la calibration ; en champ tournant chaque bobine ne chauffe qu'à moitié ; ON refusé tant que la plus chaude n'a pas refroidi), refus des valeurs non finies, des lignes de plus de 64 caractères et des calibrations hors de 1 à 50 mT.
