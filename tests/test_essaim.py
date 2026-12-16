"""Plusieurs robots dans un même champ, chacun vers sa propre cible (adressage par fréquence)."""
import random
import pytest
import simulation as S
from catalogue import ARCH, robots_du_groupe

@pytest.mark.parametrize("arch", ["TRI", "QUA"])
def test_cibles_independantes_atteintes(arch):
    mods = robots_du_groupe(ARCH[arch]["tailles"]["M"])
    rng = random.Random(42)
    for _ in range(5):
        cibles = [rng.uniform(-300e-6, 300e-6) for _ in mods]
        plan, _ = S.planifier(mods, 0.002, cibles)
        assert all(f <= 60 for f, _ in plan), "fréquence hors du pilote"
        obtenu = S.executer(mods, 0.002, plan)
        for o, c in zip(obtenu, cibles):
            assert abs(o - c) < 0.01 * 300e-6, "robot loin de sa cible"

@pytest.mark.parametrize("arch", ["TRI", "QUA"])
def test_un_seul_robot_bouge(arch):
    """On peut déplacer un robot en laissant tous les autres à leur place."""
    mods = robots_du_groupe(ARCH[arch]["tailles"]["M"])
    for i in range(len(mods)):
        cibles = [0.0] * len(mods); cibles[i] = 200e-6
        obtenu = S.executer(mods, 0.002, S.planifier(mods, 0.002, cibles)[0])
        assert all(abs(o - c) < 3e-6 for o, c in zip(obtenu, cibles))

def test_robots_identiques_non_separables():
    m = S.modele_helice(100, 30, 6, 3, 20, 6)
    with pytest.raises(ValueError):
        S.planifier([m, m], 0.002, [1e-4, -1e-4])

def test_commandes_seq_conformes_au_firmware():
    from essaim import commandes
    lignes, plan = commandes("QUA", [100, -200, 300, -400])
    assert lignes[0] == "SEQ CLEAR" and lignes[-1] == "SEQ RUN"
    etapes = [l.split() for l in lignes[1:-1]]
    assert 1 <= len(etapes) <= 32
    total_ms = 0
    for e in etapes:
        assert e[:2] == ["SEQ", "ADD"] and len(e) == 7
        f, b, ms = float(e[4]), float(e[5]), int(e[6])
        assert 0.5 <= abs(f) <= 60 and 0 < b <= 12 and ms > 0
        total_ms += ms
    assert total_ms < 10 * 60 * 1000
    assert abs(total_ms / 1000 - sum(abs(t) for _, t in plan)) < 0.01

@pytest.mark.parametrize("arch", ["TRI", "QUA"])
def test_essaim_2d(arch):
    mods = robots_du_groupe(ARCH[arch]["tailles"]["M"])
    rng = random.Random(7)
    cibles = [(rng.uniform(-200e-6, 200e-6), rng.uniform(-200e-6, 200e-6)) for _ in mods]
    pos = S.executer_2d(mods, 0.002, S.planifier_2d(mods, 0.002, cibles))
    for (x, y), (cx, cy) in zip(pos, cibles):
        assert abs(x - cx) < 3e-6 and abs(y - cy) < 3e-6

def test_commandes_2d_valides():
    from essaim import commandes_2d
    lignes, _ = commandes_2d("TRI", [(100, 50), (-200, 120), (0, -150)])
    assert len(lignes) <= 34 and {l.split()[2] for l in lignes[1:-1]} == {"0", "90"}

def test_fer_plus_aimante_que_nickel():
    ni = S.modele_helice(100, 30, 6, 3, 20, 6, materiau="Ni")
    fe = S.modele_helice(100, 30, 6, 3, 20, 6, materiau="Fe")
    rapport = S.frequence_decrochage(fe, 0.01) / S.frequence_decrochage(ni, 0.01)
    assert abs(rapport - S.MATERIAUX["Fe"] / S.MATERIAUX["Ni"]) < 1e-9


def test_manoeuvre_trop_longue_refusee():
    import pytest
    import essaim
    with pytest.raises(ValueError, match="10 min"):
        essaim.commandes("TRI", [50000, -40000, 30000])
