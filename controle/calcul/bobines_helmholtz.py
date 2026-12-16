#!/usr/bin/env python3
"""Dimensionnement d'une paire de bobines de Helmholtz pour piloter un microrobot.

Exemple :
    python3 bobines_helmholtz.py --champ 10 --rayon 30 --frequence 30
Toutes les longueurs en mm, champ en mT, fréquence en Hz.
"""
import argparse, math

MU0 = 4e-7 * math.pi
RHO_CU = 1.72e-8          # ohm.m à 20 °C
# Diamètres de fil émaillé courants (mm) et courant admissible en continu (A, ~3 A/mm², bobine ventilée)
FILS = [0.3, 0.4, 0.5, 0.6, 0.71, 0.8, 1.0, 1.25, 1.5]

def champ_centre(n, i, r):
    """Champ au centre d'une paire de Helmholtz (T). n spires par bobine, r en m."""
    return (4 / 5) ** 1.5 * MU0 * n * i / r

def inductance_bobine(n, r, a):
    """Formule de Wheeler pour une bobine courte : r rayon moyen, a demi-largeur de section (m)."""
    r_in, l = r * 39.37, 2 * a * 39.37            # pouces
    return (0.8 * r_in ** 2 * n ** 2) / (6 * r_in + 9 * l + 10 * a * 39.37) * 1e-6  # H

def dimensionner(b_mT, r_mm, f_hz, i_max, n_max):
    r = r_mm / 1000
    meilleurs = []
    for d in FILS:
        i_adm = 3.0 * math.pi * (d / 2) ** 2          # A
        i = min(i_adm, i_max)
        n = math.ceil(b_mT / 1000 * r / ((4 / 5) ** 1.5 * MU0 * i))
        if n > n_max:
            continue
        i_req = b_mT / 1000 * r / ((4 / 5) ** 1.5 * MU0 * n)
        longueur = 2 * math.pi * r * n                  # m, une bobine
        section = math.pi * (d / 2000) ** 2
        res = RHO_CU * longueur / section               # ohm, une bobine
        cote = math.sqrt(n) * d * 1.1 / 1000            # section carrée approx. (m)
        L = inductance_bobine(n, r, cote / 2)
        z = math.hypot(res, 2 * math.pi * f_hz * L)
        u = 2 * z * i_req                               # deux bobines en série
        p = 2 * res * i_req ** 2
        masse = 2 * longueur * section * 8960 * 1000    # g
        meilleurs.append(dict(fil=d, spires=n, courant=i_req, r=2 * res, L=2 * L * 1000,
                              tension=u, puissance=p, masse=masse, fc=res / (2 * math.pi * L)))
    return meilleurs

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--champ", type=float, default=10, help="champ visé au centre (mT)")
    ap.add_argument("--rayon", type=float, default=30, help="rayon moyen des bobines (mm)")
    ap.add_argument("--frequence", type=float, default=30, help="fréquence max de rotation (Hz)")
    ap.add_argument("--courant-max", type=float, default=3.0, help="courant max du driver (A)")
    ap.add_argument("--spires-max", type=int, default=600)
    a = ap.parse_args()
    print(f"Paire de Helmholtz : rayon {a.rayon} mm, écart entre bobines {a.rayon} mm, champ {a.champ} mT, {a.frequence} Hz")
    print(f"{'fil mm':>6} {'spires':>6} {'I (A)':>6} {'R (ohm)':>7} {'L (mH)':>7} {'U (V)':>6} {'P (W)':>6} {'cuivre g':>8} {'fc Hz':>6}")
    for s in dimensionner(a.champ, a.rayon, a.frequence, a.courant_max, a.spires_max):
        print(f"{s['fil']:>6} {s['spires']:>6} {s['courant']:>6.2f} {s['r']:>7.2f} {s['L']:>7.2f} {s['tension']:>6.1f} {s['puissance']:>6.1f} {s['masse']:>8.0f} {s['fc']:>6.0f}")
    print("Valeurs pour 2 bobines en série. Choisir U <= tension du driver et P < 15 W par paire sans refroidissement.")
    print("Zone de champ uniforme à ±1 % : sphère d'environ", round(0.2 * a.rayon * 2, 1), "mm de diamètre.")

if __name__ == "__main__":
    main()
