"""Robot à interrupteur thermique (scripts/interrupteur.py)."""
import math
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import interrupteur as I  # noqa: E402


def test_aimantation_nulle_au_dessus_du_point_de_curie():
    for mat, (ms0, tc, _) in I.MATERIAUX_CURIE.items():
        assert I.aimantation(mat, tc + 0.1) == 0.0
        assert 0 < I.aimantation(mat, tc - 10) < ms0
        assert I.aimantation(mat, tc - 20) > I.aimantation(mat, tc - 5)


def test_facteurs_demagnetisants():
    na, nr = I.demagnetisants(3)
    assert math.isclose(na + 2 * nr, 1.0)
    assert 0.10 < na < 0.12          # valeur tabulée ≈ 0,109 pour un rapport 3
    with pytest.raises(ValueError):
        I.demagnetisants(1)


def test_actif_a_froid_inactif_a_chaud_et_reversible():
    for mat in ("ferrite-35", "ferrite-45", "nicu-45"):
        tc = I.MATERIAUX_CURIE[mat][1]
        assert I.etat(mat, tc - 10)[0] and not I.etat(mat, tc + 2)[0]
        assert I.etat(mat, tc - 10) == I.etat(mat, tc - 10)   # sans mémoire : repart en refroidissant
        assert I.etat(mat, tc + 2)[2] == 0.0


def test_coupure_proche_du_point_de_curie():
    for mat, (_, tc, _) in I.MATERIAUX_CURIE.items():
        assert tc - 3 < I.temperature_de_coupure(mat) <= tc


def test_vitesse_comparable_au_millirobot():
    actif, fd, v = I.etat("ferrite-45", 20)
    assert actif and fd > I.FREQ_COMMANDE and 0.05 < v < 2     # mm/s dans la glycérine


def test_adressage_thermique():
    cons = I.adressage_thermique("ferrite-35", "ferrite-60")
    assert cons["tous_actifs_C"] < cons["seul_ferrite-60_C"] < cons["aucun_C"]
    assert I.etat("ferrite-35", cons["tous_actifs_C"])[0] and I.etat("ferrite-60", cons["tous_actifs_C"])[0]
    assert not I.etat("ferrite-35", cons["seul_ferrite-60_C"])[0] and I.etat("ferrite-60", cons["seul_ferrite-60_C"])[0]
    assert not any(I.etat(m, cons["aucun_C"])[0] for m in ("ferrite-35", "ferrite-60"))
    with pytest.raises(ValueError):
        I.adressage_thermique("nicu-45", "ferrite-45")         # même point de Curie : impossible à séparer


def test_frequence_trop_haute_signalee():
    with pytest.raises(ValueError):
        I.temperature_de_coupure("ferrite-45", f_hz=50)
