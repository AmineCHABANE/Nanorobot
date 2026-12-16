"""Caractérisation automatique (v0.7) : balayage borné, film synthétique, décrochage retrouvé."""
import math, os, sys
import numpy as np
import pytest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "controle", "pilote_auto"))
from caracteriser import plan_balayage, commandes, analyser, DUREE_MAX_S
from pilote_auto import detecter
from recalage import vitesse_modele
import simulation as S


def test_plan_borne_et_aller_retour():
    plan = plan_balayage(1, 60, 12, 4)
    assert len(plan) == 24 and plan[0] == (1.0, 4) and plan[1] == (-1.0, 4)
    assert abs(plan[-1][0]) == 60.0
    assert sum(d for _, d in plan) < DUREE_MAX_S
    with pytest.raises(ValueError):
        plan_balayage(1, 60, 40, 20)          # 26 min : refusé
    with pytest.raises(ValueError):
        plan_balayage(1, 100, 12, 4)          # au-delà de la limite firmware


def test_commandes_valides_pour_le_firmware():
    for lignes, _ in commandes(plan_balayage(2, 40, 5, 3), champ_mT=4):
        assert lignes[0] == "B 4" and lignes[-1] == "ON"
        assert lignes[2] in ("SENS 1", "SENS -1")
        assert 0.5 <= float(lignes[3].split()[1]) <= 60
        assert all(len(l) <= 64 for l in lignes)


def _film(s_um, fd, plan, um_par_px=2.0, fps=20, bruit=0.0, graine=1):
    """Fabrique les images d'un robot (disque sombre) et les passe au vrai détecteur."""
    rng = np.random.default_rng(graine)
    yy, xx = np.mgrid[0:120, 0:400]
    traces, x = [], 200.0 * um_par_px
    for f, d in plan:
        v = math.copysign(vitesse_modele(abs(f), s_um, fd), f)
        for k in range(int(d * fps)):
            t = k / fps
            px = (x + v * t) / um_par_px
            img = 200 + rng.normal(0, 3, xx.shape)
            img[(xx - px) ** 2 + (yy - 60) ** 2 < 36] = 40
            pos = detecter(img)
            assert pos is not None
            traces.append((f, t, pos[0] * um_par_px, pos[1] * um_par_px + rng.normal(0, bruit)))
        x += v * d
    return traces


def test_retrouve_le_decrochage_depuis_un_film():
    plan = plan_balayage(1, 40, 8, 2)
    traces = _film(s_um=1.5, fd=14.0, plan=plan)
    r = analyser(traces)
    assert r["decrochage_Hz"] == pytest.approx(14.0, rel=0.08)
    assert r["pas_um_par_tour"] == pytest.approx(1.5, rel=0.08)
    assert r["frequence_conseillee_Hz"] == pytest.approx(0.7 * r["decrochage_Hz"], abs=0.01)
    assert not r["decrochage_hors_balayage"]


def test_recale_l_efficacite_magnetique():
    """Robot réel deux fois plus aimanté que supposé : l'efficacité corrigée double."""
    p = (100, 30, 6, 3, 20, 6)
    vrai = S.modele_helice(*p, efficacite_moment=2 * S.EFFICACITE_HELICE)
    fd = S.frequence_decrochage(vrai, 0.002)
    s = vrai.B / vrai.A * 2 * math.pi * 1e6
    plan = plan_balayage(1, 60, 10, 2)
    traces = []
    for f, d in plan:
        v = math.copysign(vitesse_modele(abs(f), s, fd), f)
        traces += [(f, t / 10, v * t / 10, 0.0) for t in range(int(d * 10))]
    r = analyser(traces, p, champ_mT=2)
    assert r["efficacite_corrigee"] == pytest.approx(2 * S.EFFICACITE_HELICE, rel=0.05)


def test_trop_peu_de_mesures():
    with pytest.raises(ValueError):
        analyser([(5, 0, 0, 0), (5, 1, 5, 0)])
