# Idées et feuille de route

Chaque idée a un statut : **fait** (code + tests dans ce dépôt), **prochaine** (faisable avec les outils actuels), **recherche** (demande un laboratoire ou une technique nouvelle).

## Robots

| Idée | Statut | Ce que ça apporte | Comment |
| --- | --- | --- | --- |
| Nageur-foreuse (FOR) | fait | Pénètre gels, biofilms, caillots modèles | Hélice + pointe conique |
| Pelleteuse (PEL) | fait | Rassemble particules et micro-pièces | Culbuteur + pelle inclinée |
| Barreau agitateur (AGI) | fait | Mélange un micro-puits sans pièce mobile câblée | Bâtonnet nickelé, champ tournant dans le plan |
| Sphère roulante Janus (SPH) | fait | Transport sur surface, même inclinée | Demi-couche de nickel par dépôt directionnel |
| Culbuteur millimétrique (CUM) | fait | Kit éducatif imprimable à la maison | Plaque + godet d'aimant, glycérine |
| Duo à adressage sélectif (DUO) | fait | Piloter un robot parmi deux avec un seul champ | Deux tailles = deux fréquences de décrochage |
| Pilote automatique par caméra | fait | Amène un robot à une cible sans intervention | `controle/pilote_auto/`, détection + régulation |
| Trio et quatuor (TRI, QUA) | fait | Chaque robot vers sa propre cible avec un seul champ | Matrice des vitesses par fréquence inversée, `scripts/essaim.py` |
| Pince souple à deux mâchoires | prochaine | Saisir et relâcher sans pousser | Résine IP-PDMS, fermeture par champ fixe |
| Nageur à queue souple | prochaine | Plus rapide dans les liquides épais | Tête rigide + queue en hydrogel (Purdue 2023) |
| Robot à interrupteur thermique | prochaine | Désactivation définitive programmée | Hydrogel qui se dissout au-dessus d'une température |
| Trajectoires programmées (SEQ) | fait | Enchaîner directions, fréquences et durées | `SEQ ADD/RUN`, arrêt d'urgence prioritaire |
| Robot porte-capteur fluorescent | recherche | Mesure locale de pH ou d'oxygène | Colorant sensible greffé sur la cage |
| Nageur biodégradable (NAF) | fait (simulation) | Disparaît après usage | Fer sans titane ; durée de dégradation à mesurer |
| Disque optique (OPT) | recherche | Pilotage par la lumière seule | Lithographie électronique, banc laser |
| Cage ADN à verrou (ADN) | recherche | Ouverture sur une molécule cible | Origami ADN, aptamères |

## Logiciel et outils

| Idée | Statut | Apport |
| --- | --- | --- |
| Catalogue généré + 267 STL | fait | Un fichier par robot imprimable |
| Simulation de nage, décrochage, roulement | fait | Choisir la fréquence et le champ avant d'imprimer |
| Firmware testé sur PC | fait | Sécurité vérifiée sans matériel |
| Calibration automatique au capteur à effet Hall | fait | `CALAUTO`, compense des bobines inégales |
| Interface web de pilotage (WebSerial) | fait | `controle/web/pilote.html` |
| Recalage de la simulation sur des mesures | fait | `scripts/recalage.py` corrige l'efficacité magnétique |
| Essaim en 2D | fait | `essaim.py --2d` : un passage selon x puis selon y |
| Essaim en boucle fermée | prochaine | Corriger chaque robot en continu grâce au suivi multi-robots |
| Évitement d'obstacles | prochaine | Planifier un chemin autour d'obstacles vus à la caméra |
| Robot à couche fer + hydrogel thermosensible | recherche | Désactivation par chauffage magnétique |
| Suivi vidéo multi-robots | fait | `detecter_tous` + `suivre` : identité conservée même quand ils se croisent |

## Hors périmètre, volontairement

Auto-réplication, énergie embarquée, usage sur l'humain ou l'animal sans cadre éthique et réglementaire.
