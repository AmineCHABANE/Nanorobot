"""Hélice en ruban effilé (RUB) : modèle de plaque vrillée recalé sur la mesure publiée (arXiv 2509.07959)."""
import math
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import simulation as S  # noqa: E402

GLY_PUBLIEE = S.Liquide("glycérine de l'article", 1.14, 1260.0)


def ruban(**k):
    p = dict(L=10, w_max=6.5, w_min=0.8, ep=0.5, pas=10, liquide=GLY_PUBLIEE, aimant=(2, 1))
    p.update(k)
    return S.modele_ruban(**p)


def test_recalage_sur_la_mesure_publiee():
    r = ruban()
    pas_utile = r.B / r.A * 2 * math.pi * 1e3          # mm par tour
    assert 0.3 < pas_utile < 0.5                       # 0,42 mm/tour mesuré (2,1 mm/s à 5 Hz)
    assert S.frequence_decrochage(r, 0.020) > 5        # aimant NdFeB : pas de décrochage avant 5 Hz à 20 mT


def test_geometries_impossibles_refusees():
    for k in (dict(w_min=7), dict(ep=0), dict(pas=-1), dict(L=0)):
        with pytest.raises(ValueError):
            ruban(**k)



def test_pas_d_avantage_sur_le_millirobot_avec_un_aimant_dur():
    """Conclusion de l'étude : à aimant NdFeB égal, le ruban ne bat pas l'hélice MIL-M (docs/idees.md)."""
    rub = ruban(liquide=S.GLYCERINE)
    mil = S.modele_helice(12, 4, 1, 3, 4.6, 1.0, liquide=S.GLYCERINE, unite=1e-3, aimant=(2, 1))
    v_rub, v_mil = S.nager(rub, 0.005, 5), S.nager(mil, 0.005, 5)
    assert v_rub < v_mil
    # vitesse maximale avant décrochage (aimant faible ou doux) : du même ordre
    vmax = lambda m: m.B / m.A * S.frequence_decrochage(m, 0.005) * 2 * math.pi
    assert 0.7 < vmax(rub) / vmax(mil) < 1.3
