"""Le recalage doit retrouver les vrais paramètres à partir de mesures bruitées."""
import math, random
import simulation as S
from recalage import recaler, vitesses_depuis_traces, ajuster, vitesse_modele

P = (100, 30, 6, 3, 20, 6)

def mesures_simulees(efficacite_vraie, champ_T, bruit=0.05, graine=3):
    rng = random.Random(graine)
    vrai = S.modele_helice(*P, efficacite_moment=efficacite_vraie)
    fd = S.frequence_decrochage(vrai, champ_T)
    fs = [fd * k / 10 for k in range(1, 21)]
    return [(f, S.nager(vrai, champ_T, f) * 1e6 * (1 + rng.gauss(0, bruit))) for f in fs], vrai

def test_retrouve_l_efficacite_du_moment():
    m, _ = mesures_simulees(0.08, 0.005)
    r = recaler(m, P, 0.005, efficacite=0.05)
    assert abs(r["efficacite_corrigee"] - 0.08) / 0.08 < 0.10
    assert abs(r["facteur_propulsion"] - 1) < 0.05

def test_modele_d_adler_coherent_avec_la_simulation():
    vrai = S.modele_helice(*P)
    fd = S.frequence_decrochage(vrai, 0.005); s = vrai.B / vrai.A * 2 * math.pi
    for k in (0.5, 1.5, 3.0):
        assert abs(vitesse_modele(k * fd, s, fd) - S.nager(vrai, 0.005, k * fd)) / (s * fd) < 0.03

def test_vitesse_depuis_positions_suivies():
    lignes = [(10.0, t / 10, 3 + 50 * t / 10, 7.0) for t in range(30)] + [(20.0, t / 10, 0.0, 90 * t / 10) for t in range(30)]
    v = dict(vitesses_depuis_traces(lignes))
    assert abs(v[10.0] - 50) < 1e-6 and abs(v[20.0] - 90) < 1e-6
