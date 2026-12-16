# Contribuer

## Ajouter un robot

1. Écrire la forme dans `scripts/formes.py` : une fonction qui renvoie des triangles. Relier chaque partie par un vrai recouvrement de volume (une `sphere` de soudure aux jonctions), sinon le robot se casse au développement.
2. Déclarer l'architecture dans `ARCH` (`scripts/catalogue.py`) : nom, unité, pilotage, fabrication, tailles S/M/L, et `pieces` si le lot contient plusieurs robots.
3. Ajouter son plus petit détail dans `detail_min` et son évaluation physique dans `evaluer`.
4. Ajouter ses usages **à la fin** de `USAGES` pour ne pas changer les identifiants existants.
5. Écrire un test qui prouve que le robot fait ce qu'il promet (`tests/`).

## Vérifier

```bash
pip install -r requirements-tests.txt
python -m pytest -q tests          # environ 4 minutes, fuzzing compris
python -m pyflakes scripts controle tests
```

Le firmware se teste sur PC (`tests/firmware/`) avec un Arduino simulé ; toute nouvelle commande doit y avoir son test, en particulier son comportement face à l'arrêt d'urgence.

## Règles

- Pas d'énergie embarquée, pas d'auto-réplication.
- Tout robot du domaine Santé reste marqué « laboratoire uniquement ».
- Chaque valeur non mesurée est signalée comme supposition dans la documentation.


## Sources et mesures

Toute nouvelle architecture cite sa source dans [docs/references.md](docs/references.md). Les mesures réelles se partagent avec le modèle d'issue « Résultat d'impression » ; le JSON produit par `controle/pilote_auto/caracteriser.py` suffit.
