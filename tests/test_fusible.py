"""Robot à fusible (FUS) : désactivation définitive programmée."""
import math
import os
import subprocess
import sys

import pytest

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RACINE, "scripts"))
import fusible as F  # noqa: E402


def test_moment_aimant_ordre_de_grandeur():
    # Br/µ0 ≈ 955 kA/m, volume π/4 · 1 · 2 mm³ = 1,57 mm³ → 1,5 mA·m²
    assert F.moment() == pytest.approx(1.5e-3, rel=0.02)


def test_tenue_en_couple_independante_de_la_taille():
    a = F.tenue("alginate-2", (1.0, 2.0))[0]
    b = F.tenue("alginate-2", (3.0, 0.5))[0]
    assert a == pytest.approx(b)
    assert a == pytest.approx(F.coefficient_couple("alginate-2"))


def test_tenue_inverse_du_champ():
    assert F.coefficient_couple("gelatine-porc-5", 0.005) == pytest.approx(2 * F.coefficient_couple("gelatine-porc-5", 0.010))


def test_champ_admissible_coherent():
    for g in F.GELS:
        b = F.champ_max_admissible(g)
        assert F.coefficient_couple(g, b) == pytest.approx(F.SECURITE_MIN)


def test_fusibles_retenus_tiennent_au_champ_du_banc():
    for g in ("gelatine-porc-5", "alginate-1", "alginate-2"):
        sc, sf = F.tenue(g)
        assert sc >= F.SECURITE_MIN and sf >= F.SECURITE_MIN, g


def test_gelatine_de_poisson_limitee_a_5_mT():
    assert F.tenue("gelatine-poisson-5")[0] < F.SECURITE_MIN
    assert 0.004 < F.champ_max_admissible("gelatine-poisson-5") < 0.006
    assert F.dimensionner("gelatine-poisson-5")[0] is None
    assert F.dimensionner("gelatine-poisson-5", champ_t=0.004)[0] is not None


def test_declencheurs_exclusifs():
    assert math.isinf(F.temps_chimique("gelatine-porc-5"))
    assert math.isinf(F.temps_thermique("alginate-2"))
    assert math.isfinite(F.declenchement("gelatine-porc-5"))
    assert math.isfinite(F.declenchement("alginate-2"))


def test_temps_chimique_lois_d_echelle():
    t = F.temps_chimique("alginate-2", 0.1, (1.0, 2.0))
    assert F.temps_chimique("alginate-2", 0.2, (1.0, 2.0)) == pytest.approx(t / 2)
    assert F.temps_chimique("alginate-2", 0.1, (1.0, 4.0)) == pytest.approx(4 * t)
    assert F.temps_chimique("alginate-1", 0.1, (1.0, 2.0)) == pytest.approx(t / 2)
    assert 60 < t < 1800  # quelques minutes : faisable pendant une séance


def test_temps_thermique_quelques_secondes():
    assert 0.5 < F.temps_thermique("gelatine-porc-5") < 30


def test_manchon_court_le_plus_rapide():
    l, t = F.dimensionner("alginate-2")
    assert l == pytest.approx(0.5)
    assert t < F.temps_chimique("alginate-2")


def test_surcharge_magnetique_impossible_avec_le_kit():
    assert F.GRADIENT_KIT * 10 < F.GRADIENT_RUPTURE_CAPSULE


def test_fusion_gelatine_sous_37():
    for g, (fusion, _, _, _) in F.GELS.items():
        if g.startswith("gelatine"):
            assert fusion < 37


def test_ligne_de_commande():
    r = subprocess.run([sys.executable, os.path.join(RACINE, "scripts", "fusible.py"), "--dimensionner"],
                       capture_output=True, text=True, check=True)
    assert "alginate-2" in r.stdout and "mT" in r.stdout
