# Nanorobot, l'outil tout-en-un (Windows)

Une seule application pour tout le projet, sans ligne de commande :

| Onglet | Ce qu'il fait |
| --- | --- |
| Catalogue | Chercher parmi les 324 robots (texte, domaine), lire la fiche complète, exporter les STL prêts à imprimer (un seul volume par pièce) |
| Hélice sur mesure | Saisir longueur, diamètre, filament, tours : vérification d'imprimabilité, vitesse et décrochage estimés, STL |
| Bobines | Dimensionner une paire de Helmholtz (fil, spires, courant, tension, puissance, masse de cuivre) |
| Essaim | Calculer la séquence qui envoie chaque robot d'un trio ou d'un quatuor vers sa cible (copiée dans le presse-papiers) |
| Caractérisation | Analyser un fichier de traces : décrochage mesuré, fréquence conseillée, efficacité magnétique recalée |
| Pilotage | Ouvrir l'interface de pilotage du banc dans Chrome ou Edge (USB, WebSerial) |

## Installer

**Sans rien installer** : télécharger `Nanorobot.exe` depuis la page [Releases](https://github.com/AmineCHABANE/Nanorobot/releases/latest) du dépôt (mise à jour automatiquement à chaque nouvelle version sur main) et le lancer. Au premier lancement, Windows SmartScreen peut afficher « Windows a protégé votre ordinateur » parce que l'exe n'est pas signé : cliquer sur « Informations complémentaires » puis « Exécuter quand même ». L'exe est construit automatiquement par GitHub Actions à partir des sources de ce dépôt (workflow `.github/workflows/windows.yml`), qui le vérifie avant de le publier. Son origine est attestée par une signature Sigstore : `gh attestation verify Nanorobot.exe --repo AmineCHABANE/Nanorobot` ; voir [CODE_SIGNING_POLICY.md](../CODE_SIGNING_POLICY.md).

**Depuis les sources** : installer Python 3 depuis python.org (cocher « Add python.exe to PATH »), télécharger le dépôt (bouton *Code* puis *Download ZIP*), puis double-cliquer sur `appli/Nanorobot.bat`.

Fonctionne aussi sous macOS et Linux : `python3 appli/nanorobot.py` (Tkinter requis : paquet `python3-tk` sous Linux).

## Piloter le banc sous Windows

Brancher l'ESP32 en USB. Si aucun port n'apparaît dans Chrome, installer le pilote du convertisseur USB de la carte (CP210x ou CH340, selon la puce écrite sur la carte). Puis onglet Pilotage, « Ouvrir l'interface de pilotage », « Connecter ».

## Missions NU-1

L'onglet « Missions NU-1 » lit les missions de `humanite/missions/` (ou votre propre fichier `.json`), vérifie les règles de sûreté, simule la mission et affiche les blocs `SEQ` à coller dans l'onglet Séquence de l'interface de pilotage, un bloc après l'autre. Ces blocs ne contiennent que les trajets, en boucle ouverte : sans caméra, la position dérive. Pour une vraie mission, utiliser le pilote automatique (`controle/pilote_auto`).
