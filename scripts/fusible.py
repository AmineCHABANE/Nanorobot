#!/usr/bin/env python3
"""Désactivation définitive programmée : le robot à fusible (FUS).

Le robot INT (scripts/interrupteur.py) s'arrête et repart avec la température : c'est la moitié
réversible de l'objectif d'origine « activable et désactivable ». Ce module traite l'autre moitié,
l'arrêt définitif : l'aimant du millirobot n'est pas collé mais tenu dans un manchon par un joint
de gel, le « fusible ». Quand le fusible cède, l'aimant tombe, le corps n'a plus de moment
magnétique et plus aucun champ ne peut le remettre en marche. L'aimant, dense, coule au fond
et se récupère avec un aimant : rien ne reste en circulation.

Deux déclencheurs, tous deux sans danger en classe :
- thermique : joint en gélatine, qui fond au-dessus de sa température de fusion (un bain tiède) ;
- chimique : joint en alginate de calcium, que le citrate de sodium dissout en captant le calcium
  (même chimie que le TP 11).

Ce que le module calcule (ordres de grandeur, à recaler par des mesures, voir
docs/protocole-validation.md) :
- tenue : couple magnétique maximal m B (robot bloqué, pire cas) contre la résistance au
  cisaillement du joint sur la paroi latérale du manchon, et force de gradient m ∇B contre
  l'arrachement ;
- temps de déclenchement thermique : conduction dans le joint, t ≈ e² / α ;
- temps de déclenchement chimique : front de dissolution qui avance depuis les deux bouts du
  manchon (modèle à cœur rétrécissant) : t = ν c_Ca (ℓ/2)² / (2 D c_citrate) ;
- règle de conception : la tenue en couple vaut 2 σ µ0 / (Br B), indépendante de la taille ; d'où
  le champ maximal admissible de chaque gel, et le manchon le plus court (déclenchement le plus rapide).
Limite : on suppose que le gel adhère à la résine aussi bien qu'il résiste en lui-même ; une
rupture à l'interface diminuerait la tenue, à mesurer (pousser l'aimant au champ croissant).

Données des gels : estimations, sources dans docs/idees.md. La surcharge magnétique ne peut pas
déclencher le fusible par accident : des capsules d'alginate de 2 mm ne cassent qu'au-delà de
6 T/m environ (iScience 2023, doi:10.1016/j.isci.2023.106727) et notre kit gradient donne 0,40 T/m.

    python3 scripts/fusible.py                         # tenue et temps pour les deux fusibles
    python3 scripts/fusible.py --gel alginate-2 --citrate 0.2
    python3 scripts/fusible.py --dimensionner          # manchon le plus court sûr
"""
import argparse
import math

MU0 = 4e-7 * math.pi
ALPHA_EAU = 1.43e-7          # m²/s, diffusivité thermique de l'eau (un gel à 95 % d'eau s'en approche)
D_CITRATE = 6.0e-10          # m²/s, citrate dans l'eau à 20 °C (estimation, ordre de grandeur des petits ions)
GRADIENT_KIT = 0.40          # T/m, kit gradient du banc (scripts/gradient.py)
GRADIENT_RUPTURE_CAPSULE = 6.0  # T/m, rupture de capsules d'alginate (iScience 2023)

# nom : (fusion en °C ou None, contrainte de rupture en cisaillement en Pa, calcium lié en mol/L ou 0, remarque)
GELS = {
    "gelatine-porc-5": (32.0, 1.0e4, 0.0, "gélatine de porc ou de bœuf 5 %, environ 250 bloom ; fond sous 37 °C"),
    "gelatine-poisson-5": (24.0, 5.0e3, 0.0, "gélatine de poisson 5 % : fond plus bas, se déclenche dans l'eau tiède"),
    "alginate-2": (None, 3.0e4, 0.03, "alginate de sodium 2 % réticulé au CaCl2 : ne fond pas, se dissout au citrate"),
    "alginate-1": (None, 1.5e4, 0.015, "alginate 1 % : moitié moins tenace, deux fois plus vite dissous"),
}
# Aimant et manchon du millirobot MIL-M : cylindre NdFeB, diamètre 1 mm, longueur 2 mm.
AIMANT_MM = (1.0, 2.0)
BR_NDFEB = 1.2               # T, rémanence d'un NdFeB N35 à N42
CHAMP_T = 0.010              # T, champ maximal du banc
EPAISSEUR_JOINT_MM = 0.15    # jeu radial entre aimant et manchon, rempli de gel
SECURITE_MIN = 2.0           # coefficient de sécurité visé sur la tenue


def moment(aimant_mm=AIMANT_MM, br=BR_NDFEB):
    """Moment magnétique de l'aimant en A·m²."""
    d, l = (x * 1e-3 for x in aimant_mm)
    return br / MU0 * math.pi * d * d / 4 * l


def tenue(gel, aimant_mm=AIMANT_MM, champ_t=CHAMP_T, gradient=GRADIENT_KIT):
    """Coefficients de sécurité du joint : (en couple, en arrachement)."""
    _, sigma, _, _ = GELS[gel]
    d, l = (x * 1e-3 for x in aimant_mm)
    surface = math.pi * d * l                       # paroi latérale collée
    capacite_couple = sigma * surface * d / 2
    capacite_force = sigma * surface
    m = moment(aimant_mm)
    return capacite_couple / (m * champ_t), capacite_force / (m * gradient)


def temps_thermique(gel, epaisseur_mm=EPAISSEUR_JOINT_MM, aimant_mm=AIMANT_MM):
    """Secondes pour que le joint fonde une fois le robot plongé dans un bain au-dessus de la fusion.
    Le front de chaleur doit traverser le joint et chauffer l'aimant (rayon) : on prend le plus long."""
    if GELS[gel][0] is None:
        return math.inf
    e = epaisseur_mm * 1e-3 + aimant_mm[0] * 1e-3 / 2
    return e * e / ALPHA_EAU


def temps_chimique(gel, citrate_mol_l=0.1, aimant_mm=AIMANT_MM):
    """Secondes pour que le citrate dissolve tout le joint, en entrant par les deux bouts du manchon."""
    _, _, c_ca, _ = GELS[gel]
    if c_ca <= 0:
        return math.inf
    demi = aimant_mm[1] * 1e-3 / 2
    return c_ca * demi * demi / (2 * D_CITRATE * citrate_mol_l)


def declenchement(gel, citrate_mol_l=0.1, aimant_mm=AIMANT_MM):
    """Temps de déclenchement par le moyen propre au gel (fusion ou citrate)."""
    if GELS[gel][0] is not None:
        return temps_thermique(gel, aimant_mm=aimant_mm)
    return temps_chimique(gel, citrate_mol_l, aimant_mm)


def coefficient_couple(gel, champ_t=CHAMP_T):
    """Tenue en couple, indépendante de la taille : capacité / couple = σ π d l (d/2) / (Br/µ0 π d² l / 4 · B)
    = 2 σ µ0 / (Br B). Seuls le gel et le champ comptent : on ne rattrape pas un gel trop mou
    en allongeant l'aimant."""
    _, sigma, _, _ = GELS[gel]
    return 2 * sigma * MU0 / (BR_NDFEB * champ_t)


def champ_max_admissible(gel, securite=SECURITE_MIN):
    """Champ maximal (T) que le fusible supporte avec le coefficient de sécurité voulu."""
    _, sigma, _, _ = GELS[gel]
    return 2 * sigma * MU0 / (BR_NDFEB * securite)


def dimensionner(gel, citrate_mol_l=0.1, diametre_mm=AIMANT_MM[0], champ_t=CHAMP_T, securite=SECURITE_MIN):
    """Manchon le plus court qui tient : (longueur en mm, temps de déclenchement en s), ou (None, inf).
    La tenue en couple ne dépend pas de la longueur ; l'arrachement, si, mais il garde une marge
    énorme. Le manchon le plus court (0,5 mm, limite de fabrication supposée) est donc le meilleur :
    le temps chimique varie comme le carré de la longueur."""
    if coefficient_couple(gel, champ_t) < securite:
        return None, math.inf
    l = 0.5
    while l <= 10.0:
        if tenue(gel, (diametre_mm, l), champ_t)[1] >= securite:
            return l, declenchement(gel, citrate_mol_l, (diametre_mm, l))
        l = round(l + 0.1, 2)
    return None, math.inf


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--gel", choices=sorted(GELS), help="un seul gel (défaut : tous)")
    p.add_argument("--citrate", type=float, default=0.1, help="citrate de sodium, mol/L (défaut 0,1)")
    p.add_argument("--champ", type=float, default=CHAMP_T * 1e3, help="champ maximal en mT (défaut 10)")
    p.add_argument("--dimensionner", action="store_true", help="manchon le plus court sûr")
    a = p.parse_args()
    champ = a.champ * 1e-3
    gels = [a.gel] if a.gel else sorted(GELS)
    print(f"Aimant NdFeB {AIMANT_MM[0]} x {AIMANT_MM[1]} mm, m = {moment() * 1e3:.2f} mA·m², champ {a.champ:g} mT")
    print(f"Surcharge magnétique impossible : kit {GRADIENT_KIT} T/m contre {GRADIENT_RUPTURE_CAPSULE} T/m pour casser une capsule.")
    for g in gels:
        fusion, _, _, rem = GELS[g]
        sc, sf = tenue(g, champ_t=champ)
        t = declenchement(g, a.citrate)
        mode = f"bain au-dessus de {fusion:g} °C" if fusion is not None else f"citrate {a.citrate:g} mol/L"
        etat = "tient" if min(sc, sf) >= SECURITE_MIN else "TROP FAIBLE"
        print(f"- {g} ({rem})")
        print(f"  tenue : x{sc:.1f} en couple, x{sf:.0f} en arrachement ({etat}) ; déclenchement par {mode} en {t:.0f} s")
        if a.dimensionner:
            l, tl = dimensionner(g, a.citrate, champ_t=champ)
            if l is None:
                print(f"  aucun manchon ne tient à ce champ : rester sous {champ_max_admissible(g) * 1e3:.1f} mT ou prendre un gel plus tenace")
            else:
                print(f"  manchon le plus court sûr : {l:g} mm, déclenchement en {tl:.0f} s")


if __name__ == "__main__":
    main()
