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
| Pince à deux billes aimantées (PIN) | fait (v0.6) | Saisir et relâcher sans pousser | Billes NdFeB libres : champ selon leur axe = serre, perpendiculaire = ouvre ; résine flexible obligatoire (en résine rigide l'ouverture tombe sous 0,05 mm) |
| Cube modulaire à bille (CUB) | fait (v0.6) | Structures qui s'assemblent seules, kit éducatif | Cube creux + bille NdFeB libre ; deux cubes se tiennent avec 7 à 14 fois leur poids |
| Nageur à queue souple | prochaine | Plus rapide dans les liquides épais | Tête rigide + queue en hydrogel (Purdue 2023) |
| Robot à interrupteur thermique (INT) | fait (modèle) | S'active ou se désactive avec la température, de façon réversible ; adressage thermique d'un essaim ; arrêt sûr en milieu trop chaud | Bâtonnet doux à point de Curie bas (ferrite thermique 35/45/60 °C, Ni-Cu, gadolinium) à la place de l'aimant du MIL-M : `scripts/interrupteur.py`. Reste : pièce STL et mesures |
| Désactivation définitive programmée (FUS) | calculé | Arrêt définitif sans retour possible : moitié manquante de « activable et désactivable » (INT fait le réversible) | `scripts/fusible.py` : l'aimant n'est pas collé mais tenu dans son manchon par un joint de gel. Gélatine 5 % : fond au-dessus de 32 °C en quelques secondes (bain tiède) ; alginate de calcium 2 % : dissous par le citrate 0,1 mol/L en 4 min environ pour un manchon de 2 mm, 16 s pour 0,5 mm. Règle trouvée : la tenue en couple vaut 2 σ µ0 / (Br B), indépendante de la taille, d'où un champ maximal par gel (gélatine de poisson : 5 mT). La surcharge magnétique ne peut pas déclencher le fusible (kit 0,40 T/m contre 6 T/m, iScience 2023). Associer INT (thermique, réversible) à un fusible chimique, pas thermique, pour garder deux canaux séparés. Reste : manchon STL, mesurer la tenue réelle et l'adhérence gel/résine (TP 11) |
| Trajectoires programmées (SEQ) | fait | Enchaîner directions, fréquences et durées | `SEQ ADD/RUN`, arrêt d'urgence prioritaire |
| Tapis de cils inclinés (CIL, Lab Chip 2025) | écartée (v0.6) | Pomper un liquide sans pièce mobile câblée | Calcul fait : un cil de 240 × 24 µm nickelé (150 nm) ne fléchit que d'environ 0,03° à 10 mT, même en IP-PDMS. Il faut des cils en composite chargé de poudre NdFeB : hors de nos procédés pour l'instant |
| Patineur d'interface (GER) | calculé | Ramasser microplastiques ou gouttes d'huile à la surface | `scripts/patineur.py` : plaque 8 x 8 mm, 4 pattes cirées de 10 mm (marge de flottaison 6), aimant 0,5 x 0,5 mm, 10 mm/s à GRAD 4 %, glissade 4 mm à couper avant le bord ; une zone de 20 x 20 mm nettoyée en 13 s. Le gros aimant des nageurs était 30 fois trop fort. Reste : mesurer l'efficacité des pattes et du peigne (supposées 50 % et 70 %), mission NU-1 avec le fil humanité (PMC9837820) |
| Micro-turbine de recirculation (TUR) | prochaine | Pompe d'organe sur puce sans tube ni moteur | Rotor à 4 pales dans une boucle imprimée d'un seul tenant (HardwareX 2025) |
| Hélice en ruban effilé (RUB) | écarté par calcul | Annoncé 3,5 fois plus rapide | Modèle de plaque vrillée (`simulation.modele_ruban`) recalé sur la mesure publiée (0,42 mm par tour). À aimant NdFeB 2 × 1 mm égal, dans la glycérine à 5 mT et 5 Hz : 1,7 mm/s contre 3,1 mm/s pour l'hélice MIL ; vitesse maximale avant décrochage équivalente (6 mm/s). Le gain publié se compare à une hélice à aimant doux qui décroche vers 1,2 Hz, pas à nos hélices à aimant dur. À rouvrir seulement si une mesure réelle contredit le modèle (arXiv 2509.07959) |
| Aimants NdFeB noyés pendant l'impression deux photons | recherche | Remplacer le dépôt de nickel, robot actif dès 5 mT | Purdue 2026 (PMC12803339) |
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
| Essaim en boucle fermée | fait (v0.8) | `scripts/essaim_boucle.py` : erreur divisée par plus de 3 quand le modèle se trompe de 20 % |
| Évitement d'obstacles | fait (v0.8) | `pilote_auto.py --eviter` : chemin A* autour des obstacles vus à la caméra |
| Outil tout-en-un Windows | fait (v0.8) | `Nanorobot.exe`, construit et vérifié par la CI |
| Mode gradient (`GRAD X+ 50`) | fait | Tirer un robot en ligne droite : kit de 2 BTS7960 (16 €), paire anti-Helmholtz, 0,40 T/m à 1,5 A calculés (`scripts/gradient.py`), firmware `KIT_GRADIENT`. Bouton dans l'interface web et étapes `SEQ GRAD` / `SEQ PAUSE` dans les séquences : fait |
| Missions NU-1 dans l'outil | fait | Onglet « Missions NU-1 » de `Nanorobot.exe` et `missions.py --seq` : sûreté, simulation, carte, blocs `SEQ` pour le banc. Reste : exécuter une mission en boucle fermée (trajets + gestes) avec `pilote_auto` |
| Caractérisation automatique | fait (v0.7) | `controle/pilote_auto/caracteriser.py` : balayage 1-60 Hz filmé, décrochage trouvé seul, simulation recalée |
| Surveillance continue du champ | fait | 3 capteurs Hall SS49E sur un ADS1115 (environ 5 €), `SURVEILLANCE_CHAMP` : rapport mesure / consigne par axe comparé à une référence, coupure si une bobine ou un pont lâche, alerte si du champ reste alors que tout est coupé. Reste : courbe de dérive thermique dans Nanorobot.exe |
| Union booléenne des STL | fait (v0.6) | Un seul volume par pièce, plus de vides aux recouvrements (manifold3d) |
| Sûreté du banc (chien de garde, budget thermique, double arrêt d'urgence) | fait (v0.6) | Voir `controle/nomenclature.md` |
| Robot à couche fer + hydrogel thermosensible | recherche | Désactivation par chauffage magnétique |
| Suivi vidéo multi-robots | fait | `detecter_tous` + `suivre` : identité conservée même quand ils se croisent |

## Usages à démontrer en classe (v0.6)

- **Microplastiques flottants** : cristallisoir d'eau, paillettes de polyéthylène colorées de 0,5 à 1 mm ; compter les paillettes ramassées par minute à 1, 2 et 5 Hz (PIN aujourd'hui, GER ensuite).
- **Billes de culture dans le sable** : billes d'alginate de calcium à 1 % de magnétite, colorées ou non, à moitié enfouies dans du sable humide ; la pince ne rapporte que les colorées (d'après CMU, Science Advances 2025).

## Hors périmètre, volontairement

Auto-réplication, énergie embarquée, usage sur l'humain ou l'animal sans cadre éthique et réglementaire.
