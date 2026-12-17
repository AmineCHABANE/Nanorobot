#!/usr/bin/env python3
"""Robot à interrupteur thermique (INT) : un millirobot qui s'active ou se désactive avec la température.

Idée : on remplace l'aimant permanent du millirobot MIL par un bâtonnet magnétique doux dont le
point de Curie est bas (ferrite « thermique » des interrupteurs thermiques à lame souple, alliage
nickel-cuivre, gadolinium). Sous le point de Curie, le bâtonnet s'aimante dans le champ tournant
et le robot nage. Au-dessus, il n'est plus ferromagnétique : le robot s'arrête, même si le champ
reste allumé. C'est réversible : en refroidissant, il repart.

Usages : désactivation sûre (le robot s'arrête tout seul dans un milieu trop chaud), adressage
thermique d'un essaim (deux robots de points de Curie différents, commandés séparément par la
température du bain, en plus de l'adressage par fréquence), démonstration en classe.

Modèle (ordre de grandeur, à recaler par des mesures, voir docs/protocole-validation.md) :
- aimantation à saturation Ms(T) par la formule de Kuz'min simplifiée (s = 0,5 ; p = 2,5) ;
- bâtonnet assimilé à un ellipsoïde allongé (facteurs démagnétisants Na, Nr) ;
- couple maximal d'un corps doux dans un champ tournant : non saturé V B² (1/Na − 1/Nr) / (2 µ0),
  plafonné par l'anisotropie de forme saturée µ0 V (Nr − Na) Ms(T)² / 2 ;
- décrochage : f = couple / (2 π D), avec la traînée en rotation D de l'hélice MIL (scripts/simulation.py).
Les matériaux réels ont une dispersion de ± 2 à 5 K sur le point de Curie (tolérance des fabricants).

    python3 scripts/interrupteur.py                       # tableau d'état de 15 à 60 °C
    python3 scripts/interrupteur.py --adressage ferrite-35 ferrite-45
"""
import argparse
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import simulation as S  # noqa: E402

# nom : (Ms à 0 K en A/m, point de Curie en °C, remarque)
MATERIAUX_CURIE = {
    "ferrite-35": (4.0e5, 35.0, "ferrite MnZn « thermique », point de Curie choisi à la fabrication"),
    "ferrite-45": (4.0e5, 45.0, "ferrite MnZn « thermique », point de Curie choisi à la fabrication"),
    "ferrite-60": (4.0e5, 60.0, "ferrite MnZn « thermique », point de Curie choisi à la fabrication"),
    "nicu-45": (3.0e5, 45.0, "alliage Ni-Cu (environ 28 à 30 % de cuivre), point de Curie réglé par la composition"),
    "gadolinium": (2.0e6, 19.5, "métal pur, actif seulement en dessous d'environ 19 °C"),
}
# Géométrie : hélice du MIL-M (mm) et bâtonnet doux logé à la place de l'aimant.
HELICE_MM = (12, 4, 1, 3)
BATONNET_MM = (2.0, 6.0)          # diamètre, longueur (mm) : rapport 3
LIQUIDE = S.GLYCERINE
CHAMP_T = 0.010                   # T : un corps doux donne un couple en B², il faut le champ maximal du banc
FREQ_COMMANDE = 0.5               # Hz, bas de la plage du MIL dans la glycérine


def aimantation(materiau, t_c):
    """Ms(T) en A/m ; 0 au-dessus du point de Curie."""
    ms0, tc_c, _ = MATERIAUX_CURIE[materiau]
    tau = (t_c + 273.15) / (tc_c + 273.15)
    if tau >= 1:
        return 0.0
    base = 1 - 0.5 * tau ** 1.5 - 0.5 * tau ** 2.5
    return ms0 * max(base, 0.0) ** (1 / 3)


def demagnetisants(rapport):
    """Facteurs démagnétisants (axial, radial) d'un ellipsoïde allongé de rapport longueur/diamètre > 1."""
    if rapport <= 1:
        raise ValueError("le bâtonnet doit être plus long que large")
    e = math.sqrt(rapport ** 2 - 1)
    na = (rapport / e * math.log(rapport + e) - 1) / (rapport ** 2 - 1)
    return na, (1 - na) / 2


def couple_max(materiau, t_c, champ_t=CHAMP_T, batonnet=BATONNET_MM):
    d, l = batonnet[0] * 1e-3, batonnet[1] * 1e-3
    v = math.pi * (d / 2) ** 2 * l
    na, nr = demagnetisants(l / d)
    ms = aimantation(materiau, t_c)
    non_sature = v * champ_t ** 2 * (1 / na - 1 / nr) / (2 * S.MU0)
    sature = S.MU0 * v * (nr - na) * ms ** 2 / 2
    return min(non_sature, sature)


def modele():
    l, dd, d, tours = HELICE_MM
    b = BATONNET_MM
    return S.modele_helice(l, dd, d, tours, b[1] + 1.6, 1.0, liquide=LIQUIDE, unite=1e-3, aimant=b)


def etat(materiau, t_c, champ_t=CHAMP_T, f_hz=FREQ_COMMANDE):
    """Renvoie (actif, fréquence de décrochage en Hz, vitesse en mm/s) à la température t_c (°C)."""
    mod = modele()
    fd = couple_max(materiau, t_c, champ_t) / (2 * math.pi * mod.D)
    if fd <= 0:
        return False, 0.0, 0.0
    w = 2 * math.pi * f_hz
    wr = w if f_hz <= fd else w - math.sqrt(w * w - (2 * math.pi * fd) ** 2)
    v = mod.B / mod.A * wr
    return f_hz <= fd, fd, v * 1e3


def temperature_de_coupure(materiau, champ_t=CHAMP_T, f_hz=FREQ_COMMANDE):
    """Température (°C, au 0,05 près) au-dessus de laquelle le robot décroche à f_hz."""
    bas, haut = -40.0, MATERIAUX_CURIE[materiau][1]
    if not etat(materiau, bas, champ_t, f_hz)[0]:
        raise ValueError(f"{materiau} : inactif même à {bas} °C, baisser la fréquence")
    while haut - bas > 0.05:
        milieu = (bas + haut) / 2
        bas, haut = (milieu, haut) if etat(materiau, milieu, champ_t, f_hz)[0] else (bas, milieu)
    return round(bas, 2)


def adressage_thermique(mat_a, mat_b, champ_t=CHAMP_T, f_hz=FREQ_COMMANDE, marge=5.0):
    """Trois consignes de bain : les deux robots actifs, seul le plus « chaud » actif, aucun.
    Marge de 5 K autour des coupures pour couvrir la dispersion des matériaux réels."""
    ta, tb = temperature_de_coupure(mat_a, champ_t, f_hz), temperature_de_coupure(mat_b, champ_t, f_hz)
    froid, chaud = sorted([(ta, mat_a), (tb, mat_b)])
    if chaud[0] - froid[0] < 2 * marge:
        raise ValueError("points de coupure trop proches : au moins 10 K d'écart pour un adressage fiable")
    return {"tous_actifs_C": round(froid[0] - marge, 1), f"seul_{chaud[1]}_C": round((froid[0] + chaud[0]) / 2, 1),
            "aucun_C": round(chaud[0] + marge, 1)}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--adressage", nargs=2, metavar=("MAT_A", "MAT_B"))
    ap.add_argument("--champ-mT", type=float, default=CHAMP_T * 1e3)
    ap.add_argument("--frequence", type=float, default=FREQ_COMMANDE)
    a = ap.parse_args()
    b = a.champ_mT * 1e-3
    if a.adressage:
        print(adressage_thermique(*a.adressage, champ_t=b, f_hz=a.frequence))
        return
    print(f"Robot INT (hélice MIL-M, bâtonnet {BATONNET_MM[0]} x {BATONNET_MM[1]} mm), {a.champ_mT} mT, {a.frequence} Hz, glycérine")
    for mat in MATERIAUX_CURIE:
        try:
            tc = temperature_de_coupure(mat, b, a.frequence)
        except ValueError as err:
            print(f"  {mat:11s} {err}")
            continue
        etats = " ".join(("ON " if etat(mat, t, b, a.frequence)[0] else "off") for t in range(15, 65, 5))
        print(f"  {mat:11s} coupure {tc:5.1f} °C | 15→60 °C : {etats}")


if __name__ == "__main__":
    main()
