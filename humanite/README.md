# Pôle R&D 2 : des robots au service de l'humanité

Ce dossier conçoit les **missions** et les **outils** de la plateforme modulaire NU-1 (un corps commun, des outils clipsés, un fichier par mission) et les teste en simulation avant le banc. Le corps, le banc, le firmware et Nanorobot.exe sont faits par le fil technique ; ici on part des besoins humains.

Garde-fous, vérifiés par le code (`scripts/missions.py`, fonction `verifier`) : toute mission se déroule dans un **bac fermé** sur le banc, champ de **1 à 50 mT**, **aucun usage sur l'humain ni sur l'animal**, **aucune auto-réplication**, gestes pris dans une liste fermée, champ coupé en fin de mission.

## Les besoins choisis, et pourquoi

| Besoin | Ordre de grandeur | Ce qu'un robot millimétrique peut faire aujourd'hui |
| --- | --- | --- |
| Eau propre | 1 personne sur 4 dans le monde n'a pas d'eau potable gérée en toute sécurité ([OMS-UNICEF, août 2025](https://www.who.int/news/item/26-08-2025-1-in-4-people-globally-still-lack-access-to-safe-drinking-water---who--unicef)) | Trier, compter et retirer les microplastiques d'un échantillon ; rassembler une nappe d'huile en modèle réduit |
| Diagnostic à bas coût | Analyses d'eau et de sol difficiles sans laboratoire | Porter des gouttes vers des réactifs colorés, agiter, lire la couleur à la caméra, sans pompe |
| Agriculture | 30 à 50 % des pesticides finissent dans l'air ou le sol ([MIT, 2025](https://news.mit.edu/2025/will-vegetables-future-be-fortified-using-tiny-needles-0429)) | Trier des lots de semences enrobées, préparer des essais de germination |
| Micro-fabrication | Pièces de 0,3 à 3 mm trop petites pour les doigts | Saisir et poser des micro-pièces à 0,5 mm près |
| Enseignement | Former partout, avec un banc à moins de 100 € | Missions notées en classe, même banc, même logiciel |

## Ce que fait la recherche (sources vérifiées le 17/12/2026)

| Travail | Résultat clé | Ce qu'on en retient |
| --- | --- | --- |
| Essaims de billes aimantées à « mains » polymères, Ussia et al., [ACS Nano 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC11112980) | Billes de 2,8 µm, champ tournant 5 mT à 10 Hz ; environ 80 % des bactéries captées en 30 min, microplastiques captés aussi | Le même champ tournant que notre banc suffit ; la capture vient du revêtement |
| Essaims de bactéries magnétotactiques, Song et al., [ACS Nano 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12333422/) | 5 mT à 0,5 Hz ; 83 % des microplastiques PS, 89 % des nanoplastiques, 77 à 80 % dans l'eau du robinet et de rivière, en 1 h | Le mouvement double presque le taux de capture (PET : 60 % contre 28 % sans champ) |
| MILBots en FeOx@C, Ramakrishnan et Pumera, [Environ. Sci.: Nano 2026](https://pubs.rsc.org/EN/content/articlelanding/2026/en/d5en00665a) | Capture active de nanoplastiques par micro-bâtonnets issus de MOF | Piste matériau pour un outil « éponge » futur |
| Microrobots hydrophobes à l'indigo, [ACS AMI 2022](https://dspace.vsb.cz/items/c1eee94b-34e3-4623-bb3d-e7cd0020fb2f) | Essaim qui rassemble et transporte des gouttes d'huile | Base de l'outil écumoire |
| Robot à gouttes, Sun et al., [Nanotechnology and Precision Engineering 2025](https://www.aip.org/aipp/magnetic-microrobot-mechanically-mixes-microscopic-materials) | Déplace, fusionne et fragmente des gouttes jusqu'à 1 mL, même acides | Base de l'outil godet et de la mission diagnostic |
| Microrobots magnéto-fluorescents, Senthilnathan, Oral et Pumera, [ACS AMI 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC11986900/) | Détectent l'acide picrique (214 nM) et la tétracycline (350 nM) dans l'eau ; 5 mT, 1 à 30 Hz | Un robot peut porter son capteur ; notre version bas coût : disque de bandelette lu à la caméra |
| Micro-aiguilles en soie pour plantes, Cao, Kim et Marelli, Nature Nanotechnology 2025 ([MIT](https://news.mit.edu/2025/will-vegetables-future-be-fortified-using-tiny-needles-0429)) | Fer et vitamine B12 délivrés dans la tige ; cadmium détecté en 15 min | Le geste « délivrer au bon endroit » vaut plus que le robot lui-même ; fabrication sans salle blanche |
| Microrobots souples sur les tiges, Université du Michigan ([2026](https://robotics.umich.edu/news/2026/soft-microrobots-to-rescue-plants-from-pests)) | Robots de 5 cm qui grimpent et repèrent les ravageurs, 1 M$ de l'USDA | La surveillance des cultures attire des financements publics |

## Les outils de NU-1

Décrits dans [`outils.json`](outils.json) : **pince** (existe, PIN), **écumoire flottante hydrophobe** (nouveau), **pelle** (version millimétrique de PEL), **godet à goutte** (nouveau), **palette d'agitation**, **porte-capteur colorimétrique** (nouveau). Chaque outil indique ses gestes, sa capacité, son taux de prise et le ralentissement qu'il impose au corps. Les taux de prise sont des **estimations** à recaler sur le banc.

## Les missions

Une mission est un fichier JSON dans [`missions/`](missions/) : le besoin, le corps (robot du catalogue), l'outil, le bac, les objets, le champ, et une suite de gestes (`aller`, `saisir`, `lacher`, `balayer`, `agiter`, `mesurer`, `attendre`, `pour_chaque`, `points_de_passage`). Le même fichier servira au simulateur et, plus tard, à Nanorobot.exe sur le vrai banc.

```
python scripts/missions.py                                  # simule toutes les missions
python scripts/missions.py --svg humanite/resultats --rapport humanite/resultats/README.md
python -m pytest -q tests/test_missions.py                  # 67 tests, ~4 s
```

Résultats simulés : [`resultats/README.md`](resultats/README.md), avec un dessin de trajectoire par mission. Chaque mission est jouée 50 fois (prises ratées, positions aléatoires) puis avec un outil deux fois moins fiable que prévu, pour savoir laquelle tient encore si nos estimations sont trop optimistes. Le simulateur reprend aussi l'équation thermique du firmware, bobine par bobine : dq/dt = d² − q/300 s, où d = B / calibration de l'axe (13 mT par défaut dans le firmware, ou la valeur de CAL ; `commande.calibration_mT`, 10 mT pour le banc de référence). Le champ est coupé quand la bobine la plus chaude dépasse 240, et repart sous 120. En champ tournant, chaque bobine ne voit que d²/2 ≤ 0,5 : sa charge plafonne à 150, donc le firmware ne coupe **jamais** un champ tournant. Seuls le champ fixe (serrer, lâcher) et le gradient peuvent déclencher une coupure, après environ 8 min à rapport cyclique 1, avec une reprise environ 3 min 30 plus tard. Un champ supérieur à la calibration est refusé.

Ce que montre la simulation (10 missions, les 6 outils utilisés) :

- La pince et le godet restent au-dessus de 78 % de réussite même avec un outil deux fois moins fiable ; l'écumoire tombe à 61 % : c'est l'outil à valider en premier sur le banc.
- Sur le même échantillon de 12 fragments, la **pince** (un par un) finit en 1,8 min contre 4,5 min pour la **pelle** (balayage en 3 passes), avec une réussite proche (99 % contre 98 %, 81 % contre 76 % en scénario pessimiste) : saisir vaut mieux que balayer quand les objets sont épars.
- Le micro-bioréacteur d'algues agite 12 min sur 24 sans aucune coupure thermique : le champ tournant répartit l'échauffement sur deux bobines. Ce sont les gestes en champ fixe ou en gradient qu'il faut surveiller dans les missions longues.

## Geste « tirer » (mode gradient)

Avec le kit gradient (firmware `KIT_GRADIENT=1`, `"kit_gradient": true` dans la mission), le geste `tirer` déplace le robot en ligne droite par la force m × G, un axe à la fois. Chiffres du fil technique pour EDU-04-CUM-M : 4,4 mN à 100 % sur X (0,40 T/m), 20 % de moins sur Y, frottement d'environ 0,9 mN au fond. Le simulateur refuse un gradient sous 25 % (le robot ne décolle pas), une force inférieure au frottement, et toute traction hors de la zone utile de ±10 mm autour du centre. Dans la glycérine, 50 % sur X donne environ 25 mm/s ; dans l'eau ou l'huile, la vitesse (30 mm/s au maximum) est une estimation à mesurer. Pour l'échauffement, la première bobine de l'axe porte la partie commune plus le gradient, comme dans le firmware : d = min(B / calibration + part du gradient, 1). Au-delà de 1, c'est le champ d'orientation qui est réduit, et le gradient reste entier.

## Patineur de surface (GER)

Le patineur du fil technique (`scripts/patineur.py` : plaque de 8 × 8 mm, aimant de 0,5 × 0,5 mm, 49 mg, 4 pattes cirées) se déclare dans une mission par `"corps": {"robot": "GER-M", "patineur": true}`, avec `commande.gradient` en fraction (0,04 = 4 %). Il se déplace alors par gradient sur tous ses gestes, un axe à la fois, à la vitesse donnée par la traînée du modèle (10 mm/s à 4 % sur X, moins sur Y). Le gradient est coupé une glissade avant chaque arrivée, et le patineur finit en roue libre. Le bac doit tenir dans la zone utile du gradient, soit 20 × 20 mm. Mission `eau-patineur-flottants` : 8 paillettes de polyéthylène flottantes ramenées au bord en moins d'une minute. Réussite de 91 % en moyenne et de 63 % si le peigne capture deux fois moins bien.

Pour le banc, `python scripts/missions.py humanite/missions/eau-patineur-flottants.json --seq` (ou l'onglet Missions NU-1 de Nanorobot.exe) traduit chaque tronçon en `SEQ GRAD X+|X-|Y+|Y- <%> <mT> <ms>`, puis en `SEQ PAUSE <ms>` pour la roue libre. La traction s'arrête une glissade avant la cible, et `<mT>` est le champ d'orientation `commande.champ_mT`. Ces étapes demandent le firmware avec `SEQ GRAD` (PR 41) et le kit gradient. Elles restent en boucle ouverte.

## Défi NU-1 (concours entre classes)

Une épreuve est une mission dont le bac, les objets, la cible et la durée maximale sont imposés ; chaque équipe rend sa propre version (outil, corps, champ, gestes libres). Le simulateur vérifie la conformité, joue chaque copie 50 fois et la note sur 1000 : 600 points pour la réussite moyenne, 200 pour la robustesse (outil deux fois moins fiable), 200 pour la rapidité (t_ref / (t_ref + t) : la solution fournie en a la moitié). Le champ `exigences` d'une épreuve fixe les corps autorisés, le nombre maximal d'essais de prise, les durées minimales d'agitation et de mesure, et les lieux à mesurer.

```
python scripts/missions.py --epreuve humanite/missions/eau-fragments-fond.json copies/*.json
```

## Ce qui manque pour passer au réel

1. Le corps NU-1 (fil technique) : en attendant, les missions utilisent le culbuteur millimétrique EDU-04-CUM.
2. L'exécution des fichiers mission dans Nanorobot.exe, avec la caméra pour `aller vers objet` (fil technique).
3. Une mesure réelle du taux de prise de chaque outil : 20 essais par outil suffisent pour recaler `outils.json`.
