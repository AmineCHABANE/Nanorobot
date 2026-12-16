## Ce que change cette PR

## Vérifications
- [ ] `python -m pytest -q tests` passe (ou la partie concernée, préciser)
- [ ] Firmware modifié : `g++ -std=c++17 -I tests/firmware tests/firmware/test_firmware.cpp && ./a.out`
- [ ] Nouvelle architecture : forme dans `scripts/formes.py`, entrée dans `scripts/catalogue.py`, test physique, source citée dans `docs/references.md`
- [ ] Sûreté : aucune énergie embarquée, arrêt quand le champ est coupé
- [ ] `CHANGELOG.md` mis à jour
