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
    # v0.6 : avec la masse du nickel, CAG-L et FOU-L ne nagent que 2,7 et 4,7 fois plus vite qu'ils ne coulent ;
    # marge 2 = assez pour remonter en visant 10 à 20° au-dessus de la cible (DIR lacet tangage)
    assert v > 2 * S.vitesse_sedimentation(m), "coule presque aussi vite qu'il ne nage"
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


# ---- v0.6 : cas limites relevés par l'audit ----------------------------
def test_champ_negatif_ne_bloque_pas_la_boucle():
    mod = S.modele_helice(100, 30, 6, 3, 20, 10)
    v_pos = S.nager(mod, 0.005, 10)
    v_neg = S.nager(mod, -0.005, 10)
    assert math.isfinite(v_neg) and v_neg == pytest.approx(v_pos, rel=0.05)   # champ inversé = déphasage de 180°


def test_geometrie_impossible_refusee():
    import pytest
    for args in [(100, 6, 6, 3, 20, 10), (100, 30, 6, 0, 20, 10), (10, 30, 6, 3, 20, 10), (-5, 30, 6, 3, 20, 10)]:
        with pytest.raises(ValueError):
            S.modele_helice(*args)
    with pytest.raises(ValueError):
        S.modele_helice(100, 30, 6, 3, 20, 10, materiau="Or")


def test_sedimentation_compte_le_nickel():
    mod = S.modele_helice(100, 30, 6, 3, 20, 10)
    assert mod.volume_metal > 0
    sans = (S.RHO_RESINE - S.EAU.densite) * mod.volume * S.G / mod.A
    assert S.vitesse_sedimentation(mod) > sans


def test_adressage_selectif_signale_l_impossible():
    r = S.adressage_selectif((60, 20, 4, 60, 20, 4, 0))     # deux robots identiques
    assert r["selectif_possible"] is False


def test_matrice_mal_conditionnee_refusee():
    import pytest
    with pytest.raises(ValueError):
        S._resoudre([[1.0, 1.0], [1.0, 1.0 + 1e-6]], [1.0, 2.0])


def test_rendements_centralises():
    import helice as H
    assert H.performance(H.Helice())["decrochage_Hz"] == H.performance(H.Helice(), efficacite_moment=S.EFFICACITE_HELICE)["decrochage_Hz"]
    # le culbuteur le plus lourd du catalogue tient encore avec un rendement deux fois plus faible
    assert S.couple_culbuteur(300, 100, 30, 0.010, efficacite_moment=S.EFFICACITE_PLAQUE / 2) > 1
