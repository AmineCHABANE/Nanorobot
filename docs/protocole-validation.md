# Protocole de validation réelle (« labo pilote »)

Objectif : remplacer nos hypothèses de simulation par des mesures. Tous les chiffres du catalogue
viennent aujourd'hui de `scripts/simulation.py` ; deux paramètres restent des suppositions à recaler :
l'**efficacité magnétique** (`EFFICACITE_HELICE`, `_PLAQUE`, `_BATONNET`, 5 % pour le nickel) et le
**pas utile** de chaque hélice. Chaque série de mesures envoyée par un labo, un enseignant ou un
maker corrige ces valeurs pour tout le monde.

## 1. Ce qu'il faut
- Le mini-labo (3 paires de bobines, ESP32, firmware `champ_tournant` v0.6 ou plus) calibré avec `CALAUTO`
  ou `CAL`, et si possible un capteur à effet Hall pour vérifier le champ au centre (± 10 %).
- Un robot du catalogue, imprimé et aimanté (noter l'identifiant, par exemple `FAB-03-NAG-M`,
  l'imprimante, la résine, le revêtement ou l'aimant réellement utilisé).
- Un bac de glycérine (η ≈ 1 Pa·s à 20 °C : noter la température, η varie d'environ 8 % par °C),
  une caméra au-dessus du bac, une mire ou une règle pour l'échelle (µm par pixel).

## 2. Mesure
1. Champ à 5 mT (`B 5`), robot au centre, caméra fixe, éclairage constant.
2. Lancer `python3 controle/pilote_auto/caracteriser.py --port <port> --um-par-px <échelle> --robot <id>`.
   Le balayage va de 1 à 60 Hz, aller puis retour à chaque palier, en moins de 9 min ; le champ est
   coupé entre deux paliers et à la fin, même en cas d'erreur.
3. Sans caméra reliée à l'ordinateur : filmer, relever la position (x, y) toutes les 0,5 s pour au
   moins 6 fréquences de part et d'autre du décrochage, et remplir un fichier au format ci-dessous.
4. Recommencer à 2 mT : la fréquence de décrochage doit être environ 2,5 fois plus faible (elle est
   proportionnelle au champ). Si ce n'est pas le cas, le champ réel n'est pas celui affiché.

## 3. Format du fichier (`mesures/<id>-<date>.csv`)
Séparateur `;`, décimales `.` ou `,`, lignes `#` pour les métadonnées :

```
# robot=FAB-03-NAG-M ; champ_mT=5 ; fluide=glycerine ; temperature_C=20 ; um_par_px=2.5
# imprimante=... ; resine=... ; aimantation=... ; auteur=... (facultatif)
f_Hz;t_s;x_um;y_um
4;0.0;0.0;0.0
4;0.5;58.1;1.2
-4;0.0;116.3;0.4
...
```
Une fréquence négative signifie le sens inverse (retour). Un exemple **synthétique** (ce n'est pas
une mesure) est dans `mesures/exemple-FAB-03-NAG-M.csv` ; il est relu par les tests.

## 4. Analyse et recalage
- Dans `Nanorobot.exe`, onglet Caractérisation, ou `python3 controle/pilote_auto/caracteriser.py --traces <fichier> --robot <id>` :
  vitesse à chaque fréquence, fréquence de décrochage, pas utile, efficacité corrigée, fréquence conseillée.
- Critères de validité : au moins 3 fréquences sous le décrochage et 2 au-dessus ; erreur RMS du modèle
  inférieure à 15 % de la vitesse maximale ; aller et retour à moins de 20 % l'un de l'autre (sinon le
  robot touche le fond ou une paroi).
- `python3 scripts/recalage.py` reporte l'efficacité mesurée dans la simulation. Une valeur est
  adoptée dans le catalogue quand **deux séries indépendantes** concordent à 25 % près.

## 5. Envoyer ses résultats
Ouvrir une issue « Résultat d'impression » sur le dépôt avec le fichier CSV, une photo du robot et du
montage, ou écrire à chabane.amine7@icloud.com. Les contributions retenues sont citées dans
`CHANGELOG.md` et sur le site.

## 6. Ce qu'on a déjà, honnêtement
Aucun robot du catalogue n'a encore été mesuré par nos soins. Les premières séries réelles fixeront
l'efficacité magnétique (aujourd'hui supposée) et diront quelles architectures tiennent leurs promesses.
