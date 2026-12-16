"""Essaim en boucle fermée (v0.8) : corrige des robots réels différents du modèle."""
import simulation as S
from catalogue import ARCH, robots_du_groupe
from essaim_boucle import boucle_fermee, BancSimule

P = ARCH["TRI"]["tailles"]["M"]
CHAMP = 0.002
CIBLES = [100e-6, -200e-6, 300e-6]


def reels(facteurs):
    """Mêmes géométries que le modèle, mais aimantation réelle différente (dépôt plus ou moins réussi)."""
    return [S.modele_helice(*P[k:k + 6], efficacite_moment=S.EFFICACITE_HELICE * f)
            for k, f in zip(range(1, len(P), 6), facteurs)]


def test_boucle_ouverte_rate_boucle_fermee_reussit():
    modeles = robots_du_groupe(P)
    vrais = reels([1.25, 0.8, 1.1])
    ouvert = BancSimule(vrais, CHAMP)
    ouvert.appliquer(S.planifier(modeles, CHAMP, CIBLES)[0])
    err_ouvert = max(abs(c - p) for c, p in zip(CIBLES, ouvert.pos))

    banc = BancSimule(vrais, CHAMP, bruit=0.3e-6)
    hist = boucle_fermee(modeles, CHAMP, CIBLES, banc.mesurer, banc.appliquer, iterations=10, tolerance=3e-6)
    err_ferme = max(abs(c - p) for c, p in zip(CIBLES, banc.pos))
    assert err_ouvert > 10e-6, "le cas test doit vraiment tromper la boucle ouverte"
    assert err_ferme < 4e-6 and err_ferme < err_ouvert / 5
    erreurs = [e for _, e in hist]
    assert erreurs[-1] < erreurs[0]


def test_boucle_fermee_en_2d():
    modeles = robots_du_groupe(P)
    banc = BancSimule(reels([0.85, 1.2, 1.0]), CHAMP, deux_d=True)
    cibles = [(50e-6, 120e-6), (-100e-6, 40e-6), (150e-6, -60e-6)]
    hist = boucle_fermee(modeles, CHAMP, cibles, banc.mesurer, banc.appliquer, iterations=10, tolerance=3e-6, deux_d=True)
    assert hist[-1][1] < 4e-6


def test_modele_parfait_converge_vite():
    modeles = robots_du_groupe(P)
    banc = BancSimule(modeles, CHAMP)
    hist = boucle_fermee(modeles, CHAMP, CIBLES, banc.mesurer, banc.appliquer, fraction=1.0, tolerance=1e-6)
    assert len(hist) <= 3
