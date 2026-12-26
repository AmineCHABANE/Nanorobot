# Journal des versions

## Prochaine version
- **Gradient dans les séquences et l'interface web** : `SEQ GRAD X+|X-|Y+|Y- <%> <mT> <ms>` (traction, avec un champ d'orientation) et `SEQ PAUSE <ms>` (champ nul : roue libre d'un patineur, attente) se mêlent aux étapes de champ tournant, dans les mêmes limites (32 étapes, 10 min). L'interface de pilotage a un bloc « Gradient » (axe, pourcentage au dixième, bouton Tirer) et vérifie ces étapes avant l'envoi. Sans le kit, `SEQ GRAD` est refusé.
- **Désactivation définitive programmée : robot à fusible (FUS)** (`scripts/fusible.py`) : l'aimant du millirobot est tenu dans son manchon par un joint de gel, le « fusible ». Gélatine 5 % : fond dans un bain au-dessus de 32 °C en quelques secondes. Alginate de calcium 2 % : dissous par le citrate de sodium 0,1 mol/L en 4 min environ pour un manchon de 2 mm. L'aimant tombe et coule ; le corps n'a plus de moment magnétique, l'arrêt est définitif. Règle de conception : la tenue en couple vaut 2 σ µ0 / (Br B), indépendante de la taille, d'où un champ maximal par gel (gélatine de poisson : 5 mT). La surcharge magnétique ne peut pas le déclencher par accident (kit gradient 0,40 T/m contre environ 6 T/m pour casser une capsule d'alginate). Complète INT (arrêt réversible). Ordres de grandeur, 13 tests.
- **Atlas des technologies : 27 fiches** (vérifiées le 24/12) : locomotion à l'interface eau-air (patineurs, `scripts/patineur.py`), interrupteur thermique par point de Curie (`scripts/interrupteur.py`), surveillance continue du champ (firmware `SURVEILLANCE_CHAMP`). Le gradient magnétique renvoie maintenant à `scripts/gradient.py`. Le nombre de fiches de la description des pages se calcule tout seul.

## v0.10 (23 décembre 2026)
- **Missions NU-1 plus fidèles au banc** (fil « humanité ») : budget thermique bobine par bobine, geste « tirer » par gradient, mission du patineur GER (`eau-patineur-flottants`, bac de 20 x 20 mm, roue libre après coupure).
- **Missions NU-1 dans Nanorobot.exe** (onglet « Missions NU-1 ») : choisir une mission livrée ou ouvrir son propre fichier, l'outil applique les garde-fous de sûreté, simule (réussite moyenne et pessimiste), enregistre la carte SVG et traduit les trajets en blocs `SEQ` prêts à coller dans l'interface de pilotage. `scripts/missions.py --seq` fait de même en ligne de commande. Chaque bloc respecte les limites du firmware (32 étapes, 10 min) ; une longue mission est coupée en plusieurs blocs. Boucle ouverte : les gestes d'outil se font à la main ou par le pilote automatique, et la dérive n'est pas corrigée.
- **Surveillance continue du champ** (`CHAMP`, `CHAMP ZERO`, `CHAMP REF`, option `SURVEILLANCE_CHAMP`, kit de 5 €) : trois capteurs Hall lus par un ADS1115 ; chaque seconde, le rapport mesure / consigne de chaque axe est comparé à sa référence. Une bobine qui perd 30 % ou plus de son courant pendant 3 s coupe le champ en nommant l'axe ; un champ présent alors que tout est coupé déclenche une alerte ; sans capteur, rien ne change. Testé sur PC avec un ADS1115 simulé (panne de bobine, pont collé, capteur absent) ; la CI compile la variante complète.
- **Hélice en ruban effilé (RUB) étudiée puis écartée** : modèle de plaque vrillée (`simulation.modele_ruban`, forces résistives sur plaque) recalé sur la seule mesure publiée. À aimant égal, le ruban nage moins vite que l'hélice du millirobot (1,7 contre 3,1 mm/s à 5 Hz, 5 mT, glycérine) et sa vitesse maximale est la même : le « 3,5 fois plus rapide » publié se compare à une hélice à aimant doux. Pas d'impression inutile ; 3 tests.
- **Patineur d'interface GER** (`scripts/patineur.py`) : ramasse les microplastiques flottants en glissant sur l'eau comme un gerris, tiré par le mode gradient. Flottaison par tension de surface (marge 6), traînée des pattes et du peigne, glissade après coupure, temps de nettoyage. Le calcul a fixé le dessin : l'aimant de 2 x 1 mm des nageurs lançait le patineur à 39 mm/s dès GRAD 1 % ; avec 0,5 x 0,5 mm, 10 mm/s demandent 4 %. Le firmware accepte donc `GRAD` au dixième de pour cent (minimum 0,1 %, un pas du PWM). Efficacités des pattes et du peigne : suppositions à mesurer.
- **Sûreté** : budget thermique calculé bobine par bobine à partir du rapport cyclique réel. L'ancien calcul sur (B/BMAX)² sous-estimait d'un facteur 4 l'échauffement d'une bobine faible (calibrée à 6 mT) poussée à 100 % ; elle est maintenant coupée comme les autres. En champ tournant, la puissance se répartit entre deux bobines et la coupure ne tombe plus à tort.
- **Mode gradient** (`GRAD X+|X-|Y+|Y- <%>`, kit facultatif de 2 BTS7960) : les deux bobines d'une paire sont commandées séparément ; courants opposés = gradient qui tire le robot en ligne droite, partie commune = champ d'orientation, aucune bobine au-delà de 100 %, budget thermique sur la bobine la plus chargée, arrêt d'urgence et OFF couvrent le kit. `scripts/gradient.py` : 0,40 T/m à 1,5 A sur le banc de référence, un MIL-M traverse 30 mm de glycérine en environ 2 s à 50 %. Sans le kit, `GRAD` est refusé ; la CI compile les deux variantes. Nécessaire au patineur GER et aux robots à usage général NU-1.
- **Robot à interrupteur thermique (INT)** (`scripts/interrupteur.py`) : l'aimant du millirobot est remplacé par un bâtonnet magnétique doux à point de Curie bas. Sous ce point, il nage ; au-dessus, il s'arrête même champ allumé, et repart en refroidissant. Modèle (Kuz'min, facteurs démagnétisants, couple d'un corps doux en B²) : coupure à 35, 45 ou 60 °C selon la ferrite, 19,5 °C pour le gadolinium. **Adressage thermique** : deux robots aux points de Curie distants d'au moins 10 K se commandent séparément par la température du bain. Ordres de grandeur à recaler par des mesures.

## v0.9 (17 décembre 2026)
- **Nanorobot.exe officiel** : icône, informations de version Windows (éditeur, licence, version), empreintes `SHA256SUMS.txt` et attestation de provenance Sigstore jointes à chaque release (`gh attestation verify Nanorobot.exe --repo AmineCHABANE/Nanorobot`). Signature Authenticode prête à brancher (SignPath, activée dès que les secrets existent) ; politique dans `CODE_SIGNING_POLICY.md`.
- **Atlas des technologies** (`docs/technologies.json`, `scripts/atlas_technologies.py`) : 24 technologies sourcées (fabrication, actionnement, matériaux, commande et mesure), pages FR et EN ; chaque fiche renvoie au code du dépôt et, quand il existe, au TP ou au guide pour passer à la pratique.
- **Lévitation acoustique** (`controle/levitation_acoustique/`) : ESP32 + L298N + deux émetteurs 40 kHz, commandes série, fréquence bornée, arrêt automatique après 10 min ; compilée par la CI.
- **Protocole de validation réelle** (`docs/protocole-validation.md`, `mesures/`) : mesure, format de fichier, critères de validité et recalage de l'efficacité magnétique, pour remplacer les suppositions de la simulation par des mesures.

## v0.8 (16 décembre 2026)
- **Outil tout-en-un pour Windows** (`appli/`) : `Nanorobot.exe` réunit le catalogue consultable, l'export des STL, l'hélice sur mesure, le calcul des bobines, l'essaim, la caractérisation et le pilotage. L'exe est construit par GitHub Actions, vérifié (`--verifier`) puis joint aux releases ; toute la suite de tests tourne aussi sous Windows.
- **Évitement d'obstacles** (`controle/pilote_auto/chemin.py`, option `--eviter`) : obstacles lus sur l'image, gonflés du rayon du robot, chemin A* simplifié, nouveau calcul si le robot dévie.
- **Essaim en boucle fermée** (`scripts/essaim_boucle.py`) : mesure, nouveau plan, exécution partielle, recommence. Avec des robots réels 20 % différents du modèle, l'erreur finale passe de plus de 10 µm à moins de 4 µm.

## v0.7 (16 décembre 2026)
- **Caractérisation automatique** (`controle/pilote_auto/caracteriser.py`) : balayage de 1 à 60 Hz en aller-retour (le robot reste dans le champ de la caméra), suivi vidéo, fréquence de décrochage mesurée, efficacité magnétique recalée ; durée bornée à 9 min, OFF garanti même en cas d'erreur. Testée sur un film synthétique passé au vrai détecteur.
- **Référence** : README en anglais, bibliographie sourcée (`docs/references.md`), fichier de citation (`CITATION.cff`), modèles d'issues (résultat d'impression, nouvelle architecture, bogue) et de PR, code de conduite, badge de CI.

## v0.6 (16 décembre 2026)
- **Sûreté (audit)** : le firmware refuse les valeurs non finies (`B nan`), les calibrations hors de 1 à 50 mT (`CAL 0 0 0` donnait la pleine puissance) et les lignes de plus de 64 caractères (avant : tronquées en silence) ; `STATUS` n'entretient plus le champ ; budget thermique des bobines (coupure vers 8 min à pleine puissance, ON refusé tant qu'elles sont chaudes) ; chien de garde matériel de 3 s ; axe Z déplacé du GPIO 12 (broche de démarrage) vers 18/19 ; double arrêt d'urgence (matériel en série avec EN + logiciel) et rappel 10 kΩ sur EN. **Recâbler l'axe Z.**
- **Physique** : rendements magnétiques centralisés et justifiés (`EFFICACITE_HELICE`, `_PLAQUE`, `_BATONNET`) ; le revêtement magnétique compte dans le poids (CAG-L et FOU-L ne nagent plus que 2,7 et 4,7 fois plus vite qu'ils ne coulent : viser 10 à 20° vers le haut) ; boucle infinie de `nager` avec un champ négatif corrigée ; géométries impossibles refusées ; matrice d'essaim mal conditionnée détectée ; `essaim.py` refuse les manœuvres que le firmware rejetterait (plus de 32 étapes ou de 10 min).
- **R&D** : cube modulaire à bille aimantée (CUB) et pince à deux billes (PIN) ; tapis de cils (CIL) étudié puis écarté, chiffres à l'appui (voir docs/idees.md) ; union booléenne réelle des STL (manifold3d).
- **Interface web** : durées entières, tangage borné, lignes de 64 caractères au plus, lecture du budget thermique.
- **Docs** : `docs/surete.md` corrigé (chauffer le nickel au-delà de 358 °C ne le désactive pas durablement), câblage mis à jour.
- Catalogue : 324 robots, 309 STL.

## v0.5 (16 décembre 2026)
- **Revue** : le pilote automatique ignorait l'orientation de la caméra et le sens de l'hélice ; ajout de `--rotation-camera`, `--helice-gauche` et de la commande firmware `SENS 1|-1` (absolue).
- **QA** : test aléatoire (fuzzing) des 15 architectures ; 20 robots cassés trouvés (nombre de tours non entier, hélice du millirobot hors du socle), tous corrigés par des soudures sphériques aux jonctions. Le test reste dans la suite.
- **R&D** : essaim en 2D (`scripts/essaim.py --2d`), nageur biodégradable en fer (NAF), revêtements Ni / Fe / Co dans la simulation, détection et suivi de plusieurs robots à la fois.
- Catalogue : 300 robots, 285 STL.

## v0.4
Trio et quatuor à trajectoires indépendantes, séquences `SEQ`, calibration `CALAUTO`, interface web, recalage sur mesures.

## v0.3
Six nouvelles architectures (foreuse, pelleteuse, agitateur, sphère Janus, culbuteur millimétrique, duo), pilote automatique par caméra.

## v0.2
Tests automatiques (géométrie, physique, firmware sur PC), corrections des cages et anneaux, millirobots en glycérine, CI.

## v0.1
Catalogue de 225 robots, pilote ESP32, calculateur de bobines, guide de fabrication.
