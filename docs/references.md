# Références scientifiques

Chaque modèle et chaque architecture du dépôt s'appuie sur la littérature ci-dessous. La colonne « Où » indique le fichier qui l'utilise. Une contribution qui ajoute une architecture ajoute aussi sa source ici.

## Fondements : nage à bas nombre de Reynolds

| Référence | Apport | Où |
| --- | --- | --- |
| E. M. Purcell, « Life at low Reynolds number », *Am. J. Phys.* 45, 3-11 (1977) | Pourquoi l'inertie ne compte plus ; théorème de la coquille Saint-Jacques | `scripts/simulation.py` (`reynolds`), TP 4 |
| J. Gray, G. J. Hancock, « The propulsion of sea-urchin spermatozoa », *J. Exp. Biol.* 32, 802-814 (1955) | Théorie des forces résistives (coefficients ξ<sub>t</sub>, ξ<sub>n</sub>) | `modele_helice` |
| J. Lighthill, « Flagellar hydrodynamics », *SIAM Review* 18, 161-230 (1976) | Théorie des corps élancés, validité des coefficients | `modele_helice`, `decrochage_agitateur` |
| R. Adler, « A study of locking phenomena in oscillators », *Proc. IRE* 34, 351-357 (1946) | Modèle de décrochage (vitesse moyenne au-delà de la fréquence limite) | `scripts/recalage.py`, `nager` |

## Nageurs hélicoïdaux magnétiques

| Référence | Apport | Où |
| --- | --- | --- |
| L. Zhang, J. J. Abbott, L. Dong, B. E. Kratochvil, D. Bell, B. J. Nelson, « Artificial bacterial flagella: fabrication and magnetic control », *Appl. Phys. Lett.* 94, 064107 (2009) | Premier flagelle artificiel piloté par champ tournant | NAG |
| A. Ghosh, P. Fischer, « Controlled propulsion of artificial magnetic nanostructured propellers », *Nano Lett.* 9, 2243-2245 (2009) | Hélices nanostructurées, décrochage | NAG, DUO |
| J. J. Abbott *et al.*, « How should microrobots swim? », *Int. J. Robot. Res.* 28, 1434-1447 (2009) | Comparaison champ tournant contre gradient | `docs/idees.md` (mode gradient) |
| S. Tottori *et al.*, « Magnetic helical micromachines: fabrication, controlled swimming, and cargo transport », *Adv. Mater.* 24, 811-816 (2012) | Lithographie deux photons + dépôt Ni/Ti, transport de charge | NAG, CAG, FOU, `docs/fabrication.md` |
| K. E. Peyer, L. Zhang, B. J. Nelson, « Bio-inspired magnetic swimming microrobots for biomedical applications », *Nanoscale* 5, 1259-1272 (2013) | Revue : ordres de grandeur, efficacité magnétique | `EFFICACITE_HELICE` |
| B. J. Nelson, I. K. Kaliakatsos, J. J. Abbott, « Microrobots for minimally invasive medicine », *Annu. Rev. Biomed. Eng.* 12, 55-85 (2010) | Revue, sûreté et limites d'usage | `docs/surete.md` |

## Roulement, essaims, commande

| Référence | Apport | Où |
| --- | --- | --- |
| C. Bi *et al.*, « Design of microscale magnetic tumbling robots for locomotion in multiple environments and complex terrains », *Micromachines* 9, 68 (2018) | Culbuteur (microtumbler) | CUL, CUM, PEL |
| E. Diller, S. Floyd, C. Pawashe, M. Sitti, « Control of multiple heterogeneous magnetic microrobots in two dimensions on nonspecialized surfaces », *IEEE Trans. Robot.* 28, 172-182 (2012) | Commande de plusieurs robots par un seul champ | DUO, TRI, QUA, `scripts/essaim.py` |
| MicroRoboScope, arXiv:2510.10392 (2025) | Banc ouvert, gradient par une seule bobine, fréquence en boucle fermée | `controle/pilote_auto/caracteriser.py`, idées GRAD |

## Architectures ajoutées depuis la v0.5 (veille 2025-2026)

| Référence | Apport | Où |
| --- | --- | --- |
| Cubes modulaires à bille NdFeB, arXiv:2602.19346 (2026) | Auto-assemblage par dipôles libres | CUB |
| Pince à deux aimants, Purdue 2026, PMC12803339 | Serrage et ouverture par la direction du champ ; aimants noyés pendant l'impression deux photons | PIN |
| Tapis de cils magnétiques, *Lab Chip* 2025, PMC12076189 | Pompage par cils inclinés | CIL (écartée par le calcul, voir `docs/idees.md`) |
| Ruban hélicoïdal effilé, arXiv:2509.07959 (2025) | Hélice 3,5 fois plus rapide à aimant égal | RUB (prochaine) |
| Patineur d'interface, PMC9837820 | Robot porté par la tension superficielle | GER (prochaine) |
| Pompe à turbine libre, *HardwareX* 2025, PMC12274319 | Recirculation sans tube | TUR (prochaine) |
| Microplastiques et microrobots, PMC12333422 | Contexte environnemental | TP et usages ENV |
| Nanocultures magnétiques, Carnegie Mellon, *Sci. Adv.* 2025 | Récupération magnétique de capsules de culture | Usage AGR de PIN |

## Nanorobots non magnétiques (architectures non imprimables du catalogue)

| Référence | Apport | Où |
| --- | --- | --- |
| P. W. K. Rothemund, « Folding DNA to create nanoscale shapes and patterns », *Nature* 440, 297-302 (2006) | Origami ADN | ADN |
| S. M. Douglas, I. Bachelet, G. M. Church, « A logic-gated nanorobot for targeted transport of molecular payloads », *Science* 335, 831-834 (2012) | Cage ADN à verrou moléculaire | ADN |

Les références de la veille 2025-2026 ont été trouvées par recherche bibliographique automatisée : vérifiez la version publiée avant de les citer à votre tour.
