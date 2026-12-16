"""Tests fonctionnels des architectures ajoutées en v0.3."""
import math
import pytest
import simulation as S
from catalogue import ARCH, CHAMP_MAX_T, F_MAX_FIRMWARE, evaluer

def taille(a):
    return list(ARCH[a]["tailles"].items())

@pytest.mark.parametrize("t,p", taille("FOR"))
def test_foreuse_avance_s_arrete_recule(t, p):
    m = S.modele_helice(*p[:6], charge_d=p[2] * 2.4)
    f = min(0.7 * S.frequence_decrochage(m, CHAMP_MAX_T), F_MAX_FIRMWARE)
    v = S.nager(m, CHAMP_MAX_T, f)
    assert v > 5 * S.vitesse_sedimentation(m)
    assert S.nager(m, 0.0, f) == 0.0
    assert S.nager(m, CHAMP_MAX_T, -10) < 0

@pytest.mark.parametrize("t,p", taille("PEL"))
def test_pelleteuse_bascule(t, p):
    L, l, e, pelle, _ = p
    # la pelle alourdit l'avant : on compte sa masse comme un allongement équivalent de la plaque
    assert S.couple_culbuteur(L + pelle * 0.25, l, e, CHAMP_MAX_T) > 3

@pytest.mark.parametrize("t,p", taille("AGI"))
def test_agitateur_tourne_assez_vite(t, p):
    assert S.decrochage_agitateur(p[0], p[1], CHAMP_MAX_T) > 20
    assert S.decrochage_agitateur(p[0], p[1], 0.0) == 0

@pytest.mark.parametrize("t,p", taille("SPH"))
def test_sphere_roule_a_bas_reynolds(t, p):
    r = evaluer("SPH", p)
    v = float(r["vitesse_utile"].split()[0]) * 1e-6
    assert v > 0 and r["reynolds"] < 1

@pytest.mark.parametrize("t,p", taille("CUM"))
def test_culbuteur_milli_bas_reynolds_dans_la_glycerine(t, p):
    assert evaluer("CUM", p)["reynolds"] < 1

@pytest.mark.parametrize("t,p", taille("DUO"))
def test_duo_adressage_selectif(t, p):
    r = S.adressage_selectif(p)
    assert r["fd_grand"] < r["f_selective"] < r["fd_petit"], "pas de fenêtre de fréquence sélective"
    assert r["f_selective"] <= F_MAX_FIRMWARE
    assert r["v_petit"] > 3 * r["v_grand"], "le grand robot avance encore trop"
    assert r["v_petit_commun"] > 0 and r["v_grand_commun"] > 0, "à basse fréquence les deux doivent nager"


# ---- v0.6 : cube modulaire et pince à billes ----------------------------
@pytest.mark.parametrize("t,p", taille("CUB"))
def test_cubes_restent_assembles(t, p):
    c = S.cube_modulaire(*p)
    assert c["rapport"] > 3, "deux cubes voisins doivent se tenir malgré leur poids"
    assert c["champ_voisin_mT"] < CHAMP_MAX_T * 1e3, "le champ des bobines doit dominer celui du voisin"
    assert p[0] - 2 * p[1] > 1.1 * p[2], "la bille doit pouvoir tourner librement dans le cube"


@pytest.mark.parametrize("t,p", taille("PIN"))
def test_pince_serre_et_s_ouvre(t, p):
    c = S.pince(*p)
    poids_bille_resine = 1200 * math.pi * (1e-3) ** 3 / 6 * 9.81      # bille de 1 mm à saisir
    assert c["serrage_N"] > 20 * poids_bille_resine
    assert c["ouverture_mm"] > 0.3, "les mors doivent s'ouvrir assez pour lâcher la pièce"
    assert c["champ_voisin_mT"] < 0.5 * CHAMP_MAX_T * 1e3, "le champ des bobines doit imposer l'orientation des billes"
    raide = S.pince(*p, module=S.E_RESINE_STANDARD)
    assert raide["ouverture_mm"] < 0.05, "en résine rigide la pince ne s'ouvre pas : résine flexible obligatoire"
