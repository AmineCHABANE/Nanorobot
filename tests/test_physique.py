"""Le robot doit avancer quand le champ tourne, s'arrêter quand on le coupe, reculer quand on inverse."""
import math
import pytest
import simulation as S
from catalogue import ARCH, CHAMP_MAX_T, F_MAX_FIRMWARE

HELICES = [(a, t, p) for a in ("NAG", "CAG", "FOU") for t, p in ARCH[a]["tailles"].items()]
IDS = [f"{a}-{t}" for a, t, _ in HELICES]

def modele(a, p):
    charge = {"CAG": p[6] if a == "CAG" else 0, "FOU": p[6] + 2 * p[8] if a == "FOU" else 0}.get(a, 0)
    return S.modele_helice(*p[:6], charge_d=charge)

@pytest.mark.parametrize("a,t,p", HELICES, ids=IDS)
def test_avance_sous_champ_et_s_arrete_sans(a, t, p):
    m = modele(a, p)
    f = min(0.7 * S.frequence_decrochage(m, CHAMP_MAX_T), F_MAX_FIRMWARE)
    assert S.nager(m, CHAMP_MAX_T, f) > 0
    assert S.nager(m, 0.0, f) == 0.0                     # désactivation : champ coupé

@pytest.mark.parametrize("a,t,p", HELICES, ids=IDS)
def test_marche_arriere(a, t, p):
    m = modele(a, p)
    assert S.nager(m, CHAMP_MAX_T, -10) == pytest.approx(-S.nager(m, CHAMP_MAX_T, 10), rel=1e-3)

@pytest.mark.parametrize("a,t,p", HELICES, ids=IDS)
def test_suit_la_loi_lineaire_puis_decroche(a, t, p):
    m = modele(a, p)
    fd = S.frequence_decrochage(m, CHAMP_MAX_T)
    v_lent = S.nager(m, CHAMP_MAX_T, 0.5 * fd)
    assert v_lent == pytest.approx(m.B / m.A * 2 * math.pi * 0.5 * fd, rel=0.02)
    assert S.nager(m, CHAMP_MAX_T, 2 * fd) < S.nager(m, CHAMP_MAX_T, 0.9 * fd)

@pytest.mark.parametrize("a,t,p", HELICES, ids=IDS)
def test_pilotable_en_3d_et_bas_reynolds(a, t, p):
    m = modele(a, p)
    f = min(0.7 * S.frequence_decrochage(m, CHAMP_MAX_T), F_MAX_FIRMWARE)
    assert f >= 5, "décroche trop tôt pour le pilote de référence"
    v = S.nager(m, CHAMP_MAX_T, f)
    assert v > 5 * S.vitesse_sedimentation(m), "coule plus vite qu'il ne nage"
    assert S.reynolds(v, m.longueur, S.EAU) < 1

@pytest.mark.parametrize("t,p", ARCH["CUL"]["tailles"].items())
def test_culbuteur_assez_de_couple(t, p):
    assert S.couple_culbuteur(*p[:3], CHAMP_MAX_T) > 3

@pytest.mark.parametrize("t,p", ARCH["MIL"]["tailles"].items())
def test_millirobot_bas_reynolds_dans_la_glycerine_pas_dans_l_eau(t, p):
    def v_re(liq):
        m = S.modele_helice(p[0], p[1], p[2], p[3], p[4] + 1.6, 1.0, liquide=liq, unite=1e-3, aimant=(p[4], p[5]))
        f = min(0.7 * S.frequence_decrochage(m, 0.005), 5.0)
        v = S.nager(m, 0.005, f)
        return v, S.reynolds(v, m.longueur, liq)
    v, re = v_re(S.GLYCERINE)
    assert v > 0.5e-3 and re < 1
    assert v_re(S.EAU)[1] > 1      # dans l'eau, l'inertie domine : le modèle et la démo ne tiennent plus
