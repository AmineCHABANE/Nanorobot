#!/usr/bin/env python3
"""Patineur d'interface GER : ramasser des microplastiques flottants, tiré par le mode gradient.

Le robot ne nage pas : il tient sur l'eau par la tension de surface, comme un gerris (pattes
hydrophobes), et un petit aimant le tire grâce au gradient d'une paire de bobines
(firmware KIT_GRADIENT, commande GRAD X+ <%>). Un peigne à l'avant retient les paillettes.

    python3 scripts/patineur.py                    # bilan du GER-M de référence
    python3 scripts/patineur.py --aimant 1 1       # aimant de 1 x 1 mm au lieu de 0,5 x 0,5 mm

Résultat qui fixe le dessin : le gradient du banc est bien trop fort pour un objet qui glisse
sur l'eau. Avec l'aimant de 2 x 1 mm des nageurs, GRAD 1 % lance déjà le patineur à 39 mm/s.
D'où un aimant de 0,5 x 0,5 mm (5 à 20 mm/s entre 1,5 et 11 %) et un firmware qui accepte
désormais GRAD au dixième de pour cent (un pas du PWM 10 bits).

Ce que le calcul dit, et ce qu'il ne dit pas :
- portance, poids, traînée des pattes et du peigne, inertie : ordres de grandeur physiques ;
- EFFICACITE_TENSION (part de la portance idéale 2·γ·L réellement obtenue) et EFFICACITE_CAPTURE
  (part des paillettes croisées qui restent dans le peigne) sont des SUPPOSITIONS à mesurer
  (protocole : docs/protocole-validation.md, TP « microplastiques flottants » de docs/idees.md).
Rien n'est rejeté dans la nature : la mission se fait dans un bac fermé, paillettes récupérées.
"""
from __future__ import annotations

import argparse
import math
import os
import sys
from dataclasses import dataclass

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gradient as G  # noqa: E402

MU0 = 4e-7 * math.pi
GRAV = 9.81
EAU = {"tension_N_m": 0.072, "densite": 1000.0, "viscosite": 1.0e-3}
# Vitesse minimale des ondes capillaires-gravitaires dans l'eau : en dessous, un objet qui glisse
# à la surface ne rayonne pas d'ondes et la traînée de vague est nulle (Raphaël et de Gennes, 1996).
VITESSE_ONDES_MIN_M_S = 0.23
BR_NDFEB_T = 1.3                       # N42
EFFICACITE_TENSION = 0.5               # supposition : pattes cirées ou PTFE, angle de contact ~110°
EFFICACITE_CAPTURE = 0.7               # supposition : à mesurer à 5, 10 et 20 mm/s
GRAD_MIN_POURCENT = 0.1                # un pas du PWM 10 bits : minimum accepté par le firmware
GRAD_PRECIS_POURCENT = 1.0             # en dessous, quelques pas de PWM : réglage grossier
# Gradient à 100 % sur le banc de référence (scripts/gradient.py, calibration 10 mT).
GRADIENT_MAX_T_M = G.gradient_par_champ() * 0.010


@dataclass
class Patineur:
    nom: str = "GER-M"
    corps_mm: tuple = (8.0, 8.0, 0.6)          # plaque imprimée en résine (L, l, e)
    densite_corps: float = 1180.0
    aimant_mm: tuple = (0.5, 0.5)              # cylindre NdFeB (diamètre, hauteur), aimanté selon x
    pattes: int = 4
    longueur_patte_mm: float = 10.0            # longueur au contact de l'eau
    diametre_patte_mm: float = 0.3             # fil nylon ou inox, ciré
    dents: int = 9                             # peigne de dents de 0,3 mm, au pas de 1 mm
    immersion_dents_mm: float = 1.0

    # ---- masse et flottaison
    @property
    def volume_aimant_m3(self):
        d, h = self.aimant_mm
        return math.pi * (d * 1e-3) ** 2 / 4 * h * 1e-3

    @property
    def moment_Am2(self):
        return BR_NDFEB_T / MU0 * self.volume_aimant_m3

    @property
    def masse_kg(self):
        L, l, e = self.corps_mm
        corps = L * l * e * 1e-9 * self.densite_corps
        aimant = self.volume_aimant_m3 * 7500
        d = self.diametre_patte_mm * 1e-3
        pattes = self.pattes * math.pi * d ** 2 / 4 * self.longueur_patte_mm * 1e-3 * 1150
        return corps + aimant + pattes

    @property
    def poids_N(self):
        return self.masse_kg * GRAV

    def portance_N(self, liquide=EAU, efficacite=EFFICACITE_TENSION):
        """Tension de surface sur les deux bords de chaque patte, réduite par l'efficacité supposée."""
        return efficacite * 2 * liquide["tension_N_m"] * self.pattes * self.longueur_patte_mm * 1e-3

    def marge_flottaison(self, **kw):
        return self.portance_N(**kw) / self.poids_N

    # ---- traînée
    def trainee_N(self, v, liquide=EAU):
        """Pattes transversales et dents du peigne vues comme des cylindres à moitié ou peu immergés.
        Cd d'un cylindre (White) : 1 + 10 / Re^(2/3)."""
        if v <= 0:
            return 0.0
        rho, mu = liquide["densite"], liquide["viscosite"]
        d = self.diametre_patte_mm * 1e-3
        re = max(rho * v * d / mu, 1e-6)
        cd = 1 + 10 / re ** (2 / 3)
        transversales = self.pattes / 2                       # moitié des pattes en travers du mouvement
        surface = transversales * (d / 2) * self.longueur_patte_mm * 1e-3 \
            + self.dents * d * self.immersion_dents_mm * 1e-3
        return 0.5 * rho * cd * surface * v ** 2

    def vitesse_limite(self, force_N, liquide=EAU):
        """Vitesse où la traînée équilibre la force de traction (dichotomie)."""
        if force_N <= 0:
            return 0.0
        bas, haut = 0.0, 10.0
        for _ in range(80):
            mil = (bas + haut) / 2
            if self.trainee_N(mil, liquide) < force_N:
                bas = mil
            else:
                haut = mil
        return (bas + haut) / 2

    def force_grad(self, pourcent, gradient_max=GRADIENT_MAX_T_M):
        return self.moment_Am2 * gradient_max * pourcent / 100

    def glissade(self, v0, liquide=EAU, pas=1e-4):
        """Champ coupé à la vitesse v0 : (durée, distance) pour retomber sous 1 mm/s.
        Masse ajoutée de l'eau négligée (pattes à peine immergées) : légère sous-estimation."""
        m, v, t, x = self.masse_kg, v0, 0.0, 0.0
        while v > 1e-3 and t < 60:
            a = self.trainee_N(v, liquide) / m
            v = max(v - a * pas, 0.0)
            x += v * pas
            t += pas
        return t, x

    def pourcent_pour(self, v_cible, liquide=EAU, gradient_max=GRADIENT_MAX_T_M):
        """Réglage GRAD (en %) pour atteindre v_cible. Le firmware n'accepte que 1 à 100 %."""
        return 100 * self.trainee_N(v_cible, liquide) / (self.moment_Am2 * gradient_max)


# Zone où le gradient anti-Helmholtz est à peu près constant sur le banc de référence (±10 mm du centre).
ZONE_UTILE_MM = 20.0


def collecte(robot: Patineur, v, largeur_bac_mm=ZONE_UTILE_MM, hauteur_bac_mm=ZONE_UTILE_MM, densite_par_cm2=2.0,
             efficacite=EFFICACITE_CAPTURE, capacite=40):
    """Balayage en allers-retours le long de x (GRAD X+ / X-), décalage d'une largeur de peigne selon y.

    Renvoie le nombre de paillettes ramassées, le nombre de vidages au dépôt et la durée (s)."""
    largeur_peigne = robot.dents * 1.0            # mm, pas de 1 mm
    passes = math.ceil(hauteur_bac_mm / largeur_peigne)
    paillettes = densite_par_cm2 * largeur_bac_mm * hauteur_bac_mm / 100
    ramassees = paillettes * efficacite
    vidages = math.ceil(ramassees / capacite)
    trajet_mm = passes * largeur_bac_mm + (passes - 1) * largeur_peigne
    retour_depot_mm = vidages * (largeur_bac_mm + hauteur_bac_mm) / 2      # aller-retour moyen au dépôt
    _, freinage = robot.glissade(v)
    # 1 s par demi-tour, plus la glissade à rattraper : on coupe le gradient une glissade avant le bord.
    duree = (trajet_mm + retour_depot_mm) / (v * 1000) + passes * 1.0
    return {"passes": passes, "paillettes": round(paillettes), "ramassees": round(ramassees),
            "vidages": vidages, "duree_s": duree, "glissade_mm": freinage * 1000}


def vitesse_conseillee(robot: Patineur, zone_mm=ZONE_UTILE_MM, part=0.2):
    """Plus grande vitesse (m/s, au mm/s près) dont la glissade reste sous `part` de la zone utile."""
    meilleure = 0.0
    for v_mm in range(1, 101):
        if robot.glissade(v_mm / 1000)[1] * 1000 > part * zone_mm:
            break
        meilleure = v_mm / 1000
    return meilleure


def bilan(robot: Patineur, vitesses_mm_s=(5, 10, 20)):
    lignes = [f"{robot.nom} : {robot.masse_kg * 1e6:.0f} mg, poids {robot.poids_N * 1e3:.2f} mN, "
              f"portance de tension {robot.portance_N() * 1e3:.2f} mN (marge {robot.marge_flottaison():.1f})",
              f"aimant {robot.aimant_mm[0]:g} x {robot.aimant_mm[1]:g} mm : m = {robot.moment_Am2 * 1e3:.2f} mA·m², "
              f"force à GRAD 100 % ({GRADIENT_MAX_T_M:.2f} T/m) = {robot.force_grad(100) * 1e3:.2f} mN"]
    for v in vitesses_mm_s:
        p = robot.pourcent_pour(v / 1000)
        t, x = robot.glissade(v / 1000)
        c = collecte(robot, v / 1000)
        note = " (sous le minimum du firmware)" if p < GRAD_MIN_POURCENT else (
            " (imprécis : quelques pas de PWM)" if p < GRAD_PRECIS_POURCENT else "")
        lignes.append(f"  {v:>3} mm/s : GRAD {p:5.2f} %{note}, glissade {x * 1000:4.1f} mm en {t:.1f} s, "
                      f"zone de 20 x 20 mm nettoyée en {c['duree_s']:.0f} s ({c['ramassees']} paillettes, "
                      f"{c['vidages']} vidage(s))")
    vc = vitesse_conseillee(robot)
    lignes.append(f"  vitesse conseillée : {vc * 1000:.0f} mm/s (GRAD {robot.pourcent_pour(vc):.1f} %), "
                  f"glissade sous 20 % de la zone utile")
    v_max = robot.vitesse_limite(robot.force_grad(100))
    lignes.append(f"  à GRAD 100 % : {v_max * 1000:.0f} mm/s en régime établi"
                  + (" : au-delà de 0,23 m/s, traînée de vague non comptée" if v_max > VITESSE_ONDES_MIN_M_S else ""))
    p_min_v = robot.vitesse_limite(robot.force_grad(GRAD_PRECIS_POURCENT)) * 1000
    lignes.append(f"  à GRAD 1 % (bas de la plage précise) : {p_min_v:.0f} mm/s")
    return lignes


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--aimant", nargs=2, type=float, metavar=("D_MM", "H_MM"), default=(0.5, 0.5))
    p.add_argument("--pattes", type=int, default=4)
    p.add_argument("--longueur", type=float, default=10.0, help="longueur de patte au contact (mm)")
    a = p.parse_args(argv)
    r = Patineur(aimant_mm=tuple(a.aimant), pattes=a.pattes, longueur_patte_mm=a.longueur)
    print("\n".join(bilan(r)))
    if r.marge_flottaison() < 2:
        print("ATTENTION : marge de flottaison sous 2, le robot risque de couler au premier remous")
    return 0


if __name__ == "__main__":
    sys.exit(main())
