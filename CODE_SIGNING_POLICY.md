# Politique de signature du code / Code signing policy

## Ce qui est signé

Seul `Nanorobot.exe`, construit par le workflow public [`.github/workflows/windows.yml`](.github/workflows/windows.yml) à partir de ce dépôt, est publié dans les [Releases](https://github.com/AmineCHABANE/Nanorobot/releases). Aucun fichier n'est signé hors de ce workflow, et aucun binaire tiers n'est signé sous le nom du projet.

## Garanties en place

- **Construction reproductible et publique** : chaque exe est construit sur un serveur GitHub à partir d'un commit de `main`, jamais sur un poste personnel.
- **Vérification automatique** : la suite de tests tourne sous Windows et l'exe est lancé en mode `--verifier` avant toute publication.
- **Attestation d'origine signée** (Sigstore, via GitHub) : elle prouve que le fichier vient de ce dépôt et de ce workflow. Vérification : `gh attestation verify Nanorobot.exe --repo AmineCHABANE/Nanorobot`.
- **Empreinte SHA-256** publiée avec chaque version (`SHA256SUMS.txt`).
- **Signature Authenticode** : prévue (voir ci-dessous). Tant qu'elle n'est pas active, Windows SmartScreen peut afficher un avertissement.

## Rôles

| Rôle | Personne |
| --- | --- |
| Auteur, relecteur et approbateur des versions | Amine Chabane ([@AmineCHABANE](https://github.com/AmineCHABANE)) |

Les modifications passent par des pull requests ; seules celles fusionnées dans `main` produisent une version publiée. Les comptes ayant un accès en écriture utilisent l'authentification à deux facteurs.

## Vie privée

L'application n'envoie aucune donnée : elle fonctionne hors ligne. Seul le bouton « Ouvrir l'interface de pilotage » ouvre une page locale dans le navigateur, et la liaison série avec le banc reste sur l'ordinateur. Elle ne modifie ni le registre, ni le PATH, ni le démarrage de Windows ; la supprimer suffit à la désinstaller.

## Certificat

Le certificat de signature sera délivré par l'un des deux services suivants, au choix du mainteneur :

- **SignPath Foundation** (gratuit pour les projets open source) : certificat au nom de la fondation, signature déclenchée par ce workflow après approbation manuelle de chaque version. Activation : secrets `SIGNPATH_ORGANIZATION_ID` et `SIGNPATH_API_TOKEN` du dépôt.
- **Certum Open Source Code Signing** : certificat au nom du mainteneur (« Open Source Developer »).
