#!/usr/bin/env python3
"""Mode gradient (GRAD) : tirer un robot en ligne droite avec une paire de bobines en anti-Helmholtz.

Un champ uniforme oriente un aimant sans le déplacer. Pour le tirer, il faut un gradient : on fait
passer des courants opposés dans les deux bobines d'une paire (kit gradient du firmware, commande
GRAD X+ 50). Force sur un aimant aligné : F = m · dB/dx.

    python3 scripts/gradient.py                 # gradient du banc de référence et vitesses de traction
Utilisé par le firmware (GRAD_PAR_CHAMP) et par les missions NU-1 (patineur GER, déplacements en ligne droite).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import simulation as S  # noqa: E402

MU0 = S.MU0
# Banc de référence (controle/nomenclature.md) : rayon 30 mm, écart 30 mm, 222 spires, 1,5 A pour 10 mT.
RAYON_M, ECART_M, SPIRES, COURANT_A = 0.030, 0.030, 222, 1.5


def champ_helmholtz(n=SPIRES, i=COURANT_A, r=RAYON_M, ecart=ECART_M):
    """Champ au centre (T), courants dans le même sens."""
    z = ecart / 2
    return 2 * MU0 * n * i * r ** 2 / (2 * (r ** 2 + z ** 2) ** 1.5)


def gradient_anti_helmholtz(n=SPIRES, i=COURANT_A, r=RAYON_M, ecart=ECART_M):
    """Gradient axial au centre (T/m), courants opposés : deux fois la pente d'une spire à ecart/2."""
    z = ecart / 2
    return 3 * MU0 * n * i * r ** 2 * z / (r ** 2 + z ** 2) ** 2.5


def gradient_par_champ(r=RAYON_M, ecart=ECART_M):
    """Rapport G / B (1/m) : ne dépend que de la géométrie. Valeur câblée dans le firmware (GRAD_PAR_CHAMP)."""
    return gradient_anti_helmholtz(1, 1, r, ecart) / champ_helmholtz(1, 1, r, ecart)


def force(moment_Am2, gradient_T_m):
    return moment_Am2 * gradient_T_m


def vitesse_traction(mod: S.ModeleHelice, gradient_T_m, liquide):
    """Vitesse (m/s) et nombre de Reynolds d'un robot tiré par le gradient.
    Bas Reynolds : v = F / A (traînée du modèle). Si Re > 1, traînée quadratique (Cd = 1) : v = sqrt(2F / (ρ S))."""
    f = force(mod.m, gradient_T_m)
    v = f / mod.A
    re = S.reynolds(v, mod.longueur, liquide)
    if re > 1:
        section = (mod.volume / mod.longueur) if mod.longueur else 0
        section = max(section, (mod.longueur / 3) ** 2)
        v = math.sqrt(2 * f / (liquide.densite * section))
        re = S.reynolds(v, mod.longueur, liquide)
    return v, re


def duree_traversee(distance_m, mod, gradient_T_m, liquide):
    v, _ = vitesse_traction(mod, gradient_T_m, liquide)
    return distance_m / v if v > 0 else math.inf


def main():
    b = champ_helmholtz(); g = gradient_anti_helmholtz()
    print(f"Banc de référence : {b * 1e3:.2f} mT en Helmholtz, {g:.2f} T/m en anti-Helmholtz (1,5 A) ; G/B = {gradient_par_champ():.1f} /m")
    mil = S.modele_helice(12, 4, 1, 3, 3 + 1.6, 1.0, liquide=S.GLYCERINE, unite=1e-3, aimant=(3, 1.5))
    for pct in (25, 50, 100):
        v, re = vitesse_traction(mil, g * pct / 100, S.GLYCERINE)
        print(f"  MIL-M dans la glycérine, gradient {pct:3d} % : {v * 1e3:.1f} mm/s (Re {re:.2g}), 30 mm en {0.03 / v:.1f} s")


if __name__ == "__main__":
    main()
