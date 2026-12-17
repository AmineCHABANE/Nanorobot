"""Mode gradient : calcul du banc (scripts/gradient.py) et cohérence avec le firmware."""
import math
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import gradient as G  # noqa: E402
import simulation as S  # noqa: E402

FIRMWARE = os.path.join(os.path.dirname(__file__), "..", "controle", "firmware", "champ_tournant", "champ_tournant_main.cpp")


def test_banc_de_reference():
    assert math.isclose(G.champ_helmholtz(), 0.010, rel_tol=0.01)          # 1,5 A pour 10 mT (nomenclature)
    assert 0.3 < G.gradient_anti_helmholtz() < 0.5                          # ordre de grandeur publié : 0,3 T/m


def test_constante_du_firmware():
    s = open(FIRMWARE, encoding="utf-8").read()
    x, y = (float(v) for v in re.search(r"GRAD_PAR_CHAMP\[2\] = \{ ([0-9.]+)f, ([0-9.]+)f \}", s).groups())
    assert math.isclose(x, G.gradient_par_champ(0.030, 0.030), rel_tol=0.01)    # paire X, rayon 30 mm
    assert math.isclose(y, G.gradient_par_champ(0.038, 0.038), rel_tol=0.01)    # paire Y, rayon 38 mm


def test_gradient_proportionnel_au_courant_et_geometrie():
    assert math.isclose(G.gradient_anti_helmholtz(i=3.0), 2 * G.gradient_anti_helmholtz())
    assert G.gradient_par_champ(r=0.015, ecart=0.015) > G.gradient_par_champ()   # plus petit banc, plus de gradient


def test_traction_du_millirobot():
    mil = S.modele_helice(12, 4, 1, 3, 4.6, 1.0, liquide=S.GLYCERINE, unite=1e-3, aimant=(3, 1.5))
    v1, re1 = G.vitesse_traction(mil, 0.1, S.GLYCERINE)
    v2, _ = G.vitesse_traction(mil, 0.2, S.GLYCERINE)
    assert re1 < 1 and math.isclose(v2, 2 * v1, rel_tol=1e-9)            # Stokes : vitesse proportionnelle
    assert 1e-3 < v1 < 0.05
    assert G.duree_traversee(0.03, mil, 0.0, S.GLYCERINE) == math.inf


def test_traction_rapide_bascule_en_traînee_quadratique():
    mil = S.modele_helice(12, 4, 1, 3, 4.6, 1.0, liquide=S.EAU, unite=1e-3, aimant=(3, 1.5))
    v, re = G.vitesse_traction(mil, 0.4, S.EAU)
    assert v < G.force(mil.m, 0.4) / mil.A                                 # moins que la prédiction de Stokes
