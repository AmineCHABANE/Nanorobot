# Tests et validation

`python -m pytest -q tests` lance plus de 290 tests (environ une minute). Ils tournent aussi à chaque push grâce à GitHub Actions.

## Ce qui est vérifié

| Famille | Vérification | Pourquoi |
| --- | --- | --- |
| Géométrie (18 formes) | Chaque coque est fermée et bien orientée | Sinon le logiciel d'impression ne remplit pas le volume |
| Géométrie | Le robot forme une seule pièce (coques qui se chevauchent) | Sinon il se casse en morceaux au développement |
| Géométrie | Plus petit détail ≥ 2 µm (deux photons) ou ≥ 0,5 mm (résine) | Résolution réelle des machines |
| Géométrie | Taille ≤ champ d'écriture (500 µm) ou plateau (50 mm) | Impression en une passe |
| Physique (9 nageurs) | Avance sous champ, s'arrête champ coupé, recule avec REV | Activation et désactivation |
| Physique | Vitesse proportionnelle à la fréquence puis chute après le décrochage | Cohérent avec la littérature (Shojaeian 2023) |
| Physique | Nage plus de 5 fois plus vite qu'il ne coule, Reynolds < 1 | Pilotable en 3D, modèle valable |
| Physique (culbuteurs) | Couple magnétique > 3 fois le couple de basculement | Il roule vraiment |
| Physique (millirobots) | Reynolds < 1 dans la glycérine | Démonstration fidèle au monde micro |
| Firmware (sur PC) | Coupé au démarrage, amplitude constante, champ perpendiculaire à la direction, 10 Hz exacts, REV, HOLD, OFF, arrêt d'urgence, coupure après 10 min, limites B et F | Sûreté et fonctionnement du pilote |
| Firmware (ESP32) | Compilation pour la vraie carte | Prêt à téléverser |
| Nouveaux robots (v0.3) | Foreuse avance/recule, pelleteuse bascule, agitateur dépasse 20 Hz, sphère et culbuteur millimétrique à bas Reynolds, duo : fenêtre de fréquence où le petit va 3 fois plus vite que le grand | Chaque nouveau robot fait ce qu'il promet |
| Pilote automatique | Détection précise malgré bruit et poussières, arrivée à la cible en boucle fermée, un seul démarrage, coupure si le robot est perdu | Pilotage sûr sans intervention |
| Essaims (v0.4) | Trio et quatuor : 5 jeux de cibles aléatoires atteints à 1 % près, un robot bouge seul quand on le demande, robots identiques détectés comme non séparables, séquences générées conformes au firmware | Contrôle indépendant prouvé en simulation |
| Firmware (v0.4) | SEQ : étapes, durées, sens, fin automatique, interruption par l'arrêt d'urgence, refus au-delà de 10 min ; CALAUTO : retrouve des bobines inégales (11 / 12,5 / 9 mT), refus si champ actif, capteur absent détecté | Sûreté des nouvelles commandes |
| Interface web | Bornes des commandes, cadran, validation des séquences, lecture de STATUS (Node) | L'interface n'envoie rien de dangereux |
| Recalage | Retrouve une efficacité magnétique de 8 % à 10 % près malgré 5 % de bruit | Outil fiable avant les premières mesures |
| Robustesse (v0.5) | 60 robots aux paramètres tirés au hasard (60 à 160 % des tailles) : toujours fermés et d'un seul tenant | Un utilisateur peut modifier les tailles sans casser le robot |
| Essaim 2D, matériaux, suivi (v0.5) | Cibles 2D aléatoires atteintes à 3 µm près ; fer 3,5 fois plus aimanté que le nickel ; trois robots détectés et identifiés par leur taille, identités conservées quand deux robots se croisent | Nouvelles fonctions fiables |
| Catalogue | 225 robots uniques, 19 domaines, avertissement éthique sur la santé, un STL par robot imprimable | Cohérence |

## Défauts trouvés et corrigés grâce aux tests (v0.2)

1. **Cages détachées** : la cage de transport flottait à côté de l'hélice. Ajout d'un bras qui ramène le sommet de l'hélice sur l'axe.
2. **Anneaux ouverts** : les anneaux de la cage et du godet d'aimant n'étaient pas fermés. Réécriture du balayage de tube avec transport parallèle.
3. **Ancrage fragile** : l'hélice ne touchait le disque d'ancrage que sur 1 µm. Ajout d'un bras d'ancrage.
4. **Millirobots dans l'eau** : nombre de Reynolds de 13 à 84, l'inertie domine et la démonstration ne ressemble plus au monde micro. Le kit utilise désormais de la glycérine (Reynolds 0,02 à 0,1).
5. **Traînée de la charge** : la cage et la fourche n'étaient pas comptées dans la vitesse. Elles le sont maintenant (la cage M passe de 557 à 180 µm/s).

## Défauts trouvés en v0.3

6. **Pelleteuse L trop grande** pour le champ d'écriture de 500 µm : réduite à 340 µm.
7. **Seuil de détection** : un seuil statistique détectait du bruit sur une image vide ; remplacé par un seuil robuste (médiane).

## Défauts trouvés en v0.5

8. **Robots cassés pour un nombre de tours non entier** (20 cas sur 168 tirages) : jonctions qui ne faisaient que se toucher. Corrigé par des soudures sphériques.
9. **Hélice du millirobot hors du socle** pour certaines tailles : reliée maintenant par l'axe.
10. **Pilote automatique** : supposait la caméra alignée sur les bobines et une hélice droite.

## Limites

Les simulations donnent des ordres de grandeur. Le paramètre le plus incertain est l'efficacité du moment magnétique de la couche de nickel (5 %, supposition) : il fixe la fréquence de décrochage. La première mesure réelle (étape 8 de `fabrication.md`) servira à le recaler. Aucun test ne remplace une impression réelle.
