"""Patineur d'interface GER (scripts/patineur.py) : flottaison, traction par gradient, collecte."""
import math, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import patineur as P
import gradient as G

FIRMWARE = os.path.join(os.path.dirname(__file__), "..", "controle", "firmware", "champ_tournant", "champ_tournant_main.cpp")


def test_flotte_avec_marge():
    r = P.Patineur()
    assert 30e-6 < r.masse_kg < 80e-6
    assert r.marge_flottaison() > 3
    # sans efficacité (pattes parfaitement hydrophobes) la portance double
    assert math.isclose(r.portance_N(efficacite=1.0), 2 * r.portance_N(), rel_tol=1e-9)
    # deux pattes de 2 mm ne suffisent plus
    assert P.Patineur(pattes=2, longueur_patte_mm=2).marge_flottaison() < 1


def test_moment_aimant():
    # 2 x 1 mm N42 : environ 3,2 mA·m² (même ordre que les nageurs du catalogue)
    assert math.isclose(P.Patineur(aimant_mm=(2, 1)).moment_Am2, 3.25e-3, rel_tol=0.02)
    assert math.isclose(P.GRADIENT_MAX_T_M, G.gradient_par_champ() * 0.01, rel_tol=1e-9)


def test_trainee_croissante_et_equilibre():
    r = P.Patineur()
    vs = [0.001, 0.005, 0.02, 0.1]
    t = [r.trainee_N(v) for v in vs]
    assert all(a < b for a, b in zip(t, t[1:])) and r.trainee_N(0) == 0
    f = r.force_grad(10)
    v = r.vitesse_limite(f)
    assert math.isclose(r.trainee_N(v), f, rel_tol=1e-6)
    assert math.isclose(r.pourcent_pour(v), 10, rel_tol=1e-4)


def test_le_gros_aimant_est_trop_fort():
    """Raison du choix de 0,5 x 0,5 mm : avec 2 x 1 mm, 1 % lance déjà le patineur au-delà de 30 mm/s."""
    gros, petit = P.Patineur(aimant_mm=(2, 1)), P.Patineur()
    assert gros.vitesse_limite(gros.force_grad(1)) > 0.03
    assert gros.pourcent_pour(0.010) < P.GRAD_PRECIS_POURCENT
    for v in (0.005, 0.010, 0.020):
        assert P.GRAD_PRECIS_POURCENT <= petit.pourcent_pour(v) <= 15
    assert petit.vitesse_limite(petit.force_grad(100)) < P.VITESSE_ONDES_MIN_M_S


def test_glissade_et_vitesse_conseillee():
    r = P.Patineur()
    t5, x5 = r.glissade(0.005)
    t20, x20 = r.glissade(0.020)
    assert 0 < x5 < x20 and t5 < t20 < 5
    vc = P.vitesse_conseillee(r)
    assert 0.003 <= vc <= 0.015
    assert r.glissade(vc)[1] * 1000 <= 0.2 * P.ZONE_UTILE_MM


def test_collecte():
    r = P.Patineur()
    c = P.collecte(r, 0.005)
    assert c["passes"] == math.ceil(P.ZONE_UTILE_MM / 9)
    assert c["ramassees"] <= c["paillettes"] and c["vidages"] >= 1
    plus_vite = P.collecte(r, 0.010)
    assert plus_vite["duree_s"] < c["duree_s"]
    grand = P.collecte(r, 0.005, 80, 60, capacite=10)
    assert grand["vidages"] > c["vidages"]


def test_firmware_accepte_le_reglage_fin():
    src = open(FIRMWARE, encoding="utf-8").read()
    m = re.search(r"pct < ([0-9.]+)f", src)
    assert m and float(m.group(1)) == P.GRAD_MIN_POURCENT
    assert math.isclose(P.GRAD_MIN_POURCENT / 100, 1 / 1023, rel_tol=0.03)   # un pas du PWM 10 bits


def test_ligne_de_commande(capsys):
    assert P.main([]) == 0
    out = capsys.readouterr().out
    assert "vitesse conseillée" in out and "GER-M" in out
