"""Missions de la plateforme NU-1 : format de fichier, garde-fous et simulation.

Une mission décrit un besoin humain (eau propre, diagnostic, agriculture...)
comme une suite de gestes simples (aller, saisir, lâcher, balayer, agiter,
mesurer). Ce module :

1. vérifie qu'une mission respecte les règles de sûreté du projet
   (bac fermé, champ de 1 à 50 mT, aucun usage sur l'humain, gestes connus) ;
2. la simule en 2D dans son bac pour estimer durée, objets ramenés et pauses
   de refroidissement des bobines : c'est une preuve de concept chiffrée
   avant le premier essai sur le banc ;
3. écrit un rapport Markdown et un dessin SVG de la trajectoire.

Les vitesses viennent du catalogue (vitesse utile du corps), multipliées par
le facteur de l'outil clipsé. Les taux de prise des outils sont des
estimations (humanite/outils.json) : le banc les recalera.

Utilisation :
    python scripts/missions.py                      # toutes les missions
    python scripts/missions.py humanite/missions/eau-fragments-fond.json
    python scripts/missions.py --svg humanite/resultats --rapport humanite/resultats/README.md
    python scripts/missions.py --outils mes-outils.json     # outils recalés sur vos mesures
    python scripts/missions.py --epreuve epreuve.json copies/*.json   # classement d'un défi NU-1
"""
from __future__ import annotations

import argparse
import json
import math
import os
import random
import re
import sys
from dataclasses import dataclass, field

if getattr(sys, "frozen", False):                 # dans Nanorobot.exe (PyInstaller) : données à côté des modules
    RACINE = sys._MEIPASS
else:
    RACINE = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
DOSSIER_MISSIONS = os.path.join(RACINE, "humanite", "missions")
FICHIER_OUTILS = os.path.join(RACINE, "humanite", "outils.json")
FICHIER_CATALOGUE = os.path.join(RACINE, "catalogue", "catalogue.json")

GESTES = {"aller", "saisir", "lacher", "balayer", "agiter", "mesurer", "attendre",
          "pour_chaque", "points_de_passage", "tirer"}
CHAMP_MIN_MT, CHAMP_MAX_MT = 1.0, 50.0          # bornes de CAL dans le firmware
# Modèle thermique du firmware (controle/firmware/champ_tournant), bobine par bobine : pour chaque
# bobine, dq/dt = d² - q / 300 s, d = rapport cyclique (B sur cet axe / champ de calibration) ;
# coupure quand la bobine la plus chaude dépasse 240, nouvel ON refusé tant qu'elle reste au-dessus de 120.
# En champ tournant, chaque bobine du plan ne voit en moyenne que d²/2 ; en champ fixe (HOLD,
# pour serrer ou lâcher), on suppose le pire : une seule bobine porte tout le champ.
# On suit la bobine la plus sollicitée, celle qui porte aussi les champs fixes.
TAU_THERMIQUE_S = 300.0
CHAMP_REFERENCE_MT = 10.0                        # calibration du banc de référence : B à rapport cyclique 1
                                                 # (firmware : 13 mT par défaut, ou valeur de CAL/CALAUTO ;
                                                 #  à donner dans commande.calibration_mT)


def calibration_mT(mission):
    return float(mission["commande"].get("calibration_mT", CHAMP_REFERENCE_MT))
PART_TOURNANT = 0.5                              # moyenne de cos² sur un tour
SEUIL_COUPURE = 240.0
SEUIL_REPRISE = 120.0
# Mode gradient (GRAD, kit KIT_GRADIENT=1, scripts/gradient.py) : chiffres du fil technique pour
# EDU-04-CUM-M (m = 0,011 A·m²). Force = m × G ; 0,40 T/m à 100 % sur X, 0,32 T/m sur Y.
FORCE_GRAD_X_MN = 4.4            # à 100 % de gradient sur la paire X
RAPPORT_GRAD_Y = 0.32 / 0.40
FROTTEMENT_FOND_MN = 0.9         # robot de 0,3 g au fond, µ ≈ 0,3
VITESSE_GRAD_GLYCERINE = 84.0    # mm/s à 4,4 mN (Stokes, borne haute vers Re ≈ 1)
VITESSE_GRAD_PEU_VISQUEUX = 30.0 # mm/s, eau ou huile 50 cSt : limité par le frottement, ESTIMATION à mesurer
ZONE_GRAD_MM = 10.0              # gradient à peu près uniforme sur ±10 mm autour du centre
GRAD_MIN = 0.25                  # en dessous, le robot risque de ne pas décoller du fond
GRAD_MIN_PATINEUR = 0.001        # 0,1 % : un pas de PWM, minimum du firmware (scripts/patineur.py)
TOLERANCE_ARRIVEE_MM = 0.5
DUREE_BASCULE_S = 0.5                            # réorienter le champ pour serrer ou lâcher


class MissionInvalide(ValueError):
    pass


# --------------------------------------------------------------------------- chargement

def charger_json(chemin):
    with open(chemin, encoding="utf-8") as f:
        return json.load(f)


def outils_par_id(chemin=FICHIER_OUTILS):
    return {o["id"]: o for o in charger_json(chemin)["outils"]}


def robot_catalogue(rid, chemin=FICHIER_CATALOGUE):
    for r in charger_json(chemin):
        if r["id"] == rid:
            return r
    raise MissionInvalide(f"robot {rid!r} absent du catalogue")


def vitesse_corps_mm_s(mission, robot):
    """Vitesse du corps seul : celle de la mission si donnée, sinon celle du catalogue."""
    corps = mission["corps"]
    if "vitesse_mm_s" in corps:
        return float(corps["vitesse_mm_s"])
    m = re.match(r"\s*([0-9]+(?:[.,][0-9]+)?)\s*mm/s", str(robot.get("vitesse_utile", "")))
    if not m:
        raise MissionInvalide(f"vitesse inconnue pour {robot['id']} : donner corps.vitesse_mm_s")
    return float(m.group(1).replace(",", "."))


# --------------------------------------------------------------------------- garde-fous

def _gestes_a_plat(gestes):
    for g in gestes:
        yield g
        if g.get("geste") == "pour_chaque":
            yield from _gestes_a_plat(g.get("faire", []))


def verifier(mission, outils=None):
    """Lève MissionInvalide si la mission enfreint une règle ; renvoie la liste des avertissements."""
    outils = outils or outils_par_id()
    avert = []
    for cle in ("id", "titre", "besoin", "corps", "outil", "arene", "commande", "gestes"):
        if cle not in mission:
            raise MissionInvalide(f"champ obligatoire manquant : {cle}")
    if mission.get("usage_sur_humain") or mission.get("usage_sur_animal"):
        raise MissionInvalide("usage sur l'humain ou l'animal exclu par les règles de sûreté (docs/surete.md)")
    if mission.get("auto_replication"):
        raise MissionInvalide("auto-réplication exclue par les règles de sûreté")
    arene = mission["arene"]
    if arene.get("type") != "bac_ferme":
        raise MissionInvalide("une mission se déroule dans un bac fermé sur le banc (arene.type = 'bac_ferme') : rien n'est lâché dans la nature")
    if not (arene.get("largeur_mm", 0) > 0 and arene.get("hauteur_mm", 0) > 0):
        raise MissionInvalide("dimensions du bac invalides")
    champ = float(mission["commande"].get("champ_mT", 0))
    if not (CHAMP_MIN_MT <= champ <= CHAMP_MAX_MT) or math.isnan(champ):
        raise MissionInvalide(f"champ {champ} mT hors de 1 à 50 mT (limites du firmware)")
    if mission["corps"].get("patineur"):
        pct = float(mission["commande"].get("gradient", -1))
        if not (GRAD_MIN_PATINEUR <= pct <= 1.0):
            raise MissionInvalide(f"patineur : commande.gradient (fraction de 0,001 à 1) requis, reçu {pct}")
        if not mission.get("kit_gradient"):
            raise MissionInvalide("le patineur demande le kit gradient (\"kit_gradient\": true, firmware KIT_GRADIENT=1)")
        a = mission["arene"]
        if a["largeur_mm"] > 2 * ZONE_GRAD_MM or a["hauteur_mm"] > 2 * ZONE_GRAD_MM:
            raise MissionInvalide(f"patineur : bac plus grand que la zone utile du gradient ({2 * ZONE_GRAD_MM:g} x {2 * ZONE_GRAD_MM:g} mm)")
    if mission["outil"] not in outils:
        raise MissionInvalide(f"outil inconnu : {mission['outil']}")
    outil = outils[mission["outil"]]
    for g in _gestes_a_plat(mission["gestes"]):
        nom = g.get("geste")
        if nom not in GESTES:
            raise MissionInvalide(f"geste inconnu : {nom!r}")
        if nom == "tirer":
            pct = float(g.get("gradient", 0.5))
            if mission["corps"].get("patineur"):
                raise MissionInvalide("le patineur se déplace déjà par gradient : utiliser 'aller' ou 'balayer'")
            if not (GRAD_MIN <= pct <= 1.0):
                raise MissionInvalide(f"gradient de {pct:.0%} hors de {GRAD_MIN:.0%} à 100 % : sous 25 % le robot ne décolle pas du fond")
            if not mission.get("kit_gradient"):
                raise MissionInvalide("le geste 'tirer' demande le kit gradient (\"kit_gradient\": true, firmware KIT_GRADIENT=1)")
        besoin_outil = nom in ("saisir", "lacher", "balayer") or (nom == "mesurer" and g.get("capteur", "camera") != "camera")
        if besoin_outil and nom not in outil["gestes"]:
            raise MissionInvalide(f"l'outil {outil['id']} ne sait pas faire le geste {nom}")
    calib = calibration_mT(mission)
    if not (CHAMP_MIN_MT <= calib <= CHAMP_MAX_MT):
        raise MissionInvalide(f"calibration {calib} mT hors de 1 à 50 mT (limites de CAL)")
    if champ > calib:
        raise MissionInvalide(f"champ {champ} mT au-dessus de la calibration du banc ({calib} mT) : rapport cyclique > 1")
    # En champ tournant la charge plafonne à 300 × d²/2 ≤ 150 < 240 : seuls le champ fixe
    # (serrer, lâcher) et le gradient peuvent provoquer une coupure thermique.
    return avert


# --------------------------------------------------------------------------- simulation

@dataclass
class Objet:
    nom: str
    type: str
    x: float
    y: float
    props: dict = field(default_factory=dict)
    etat: str = "libre"          # libre, porte, depose, manque

    def __post_init__(self):
        self.x0, self.y0 = self.x, self.y


@dataclass
class Rapport:
    mission: str
    titre: str
    duree_s: float = 0.0
    duree_active_s: float = 0.0
    distance_mm: float = 0.0
    pauses: int = 0
    objets_cibles: int = 0
    objets_deposes: int = 0
    objets_manques: int = 0
    mesures: list = field(default_factory=list)
    trajectoire: list = field(default_factory=list)
    journal: list = field(default_factory=list)
    avertissements: list = field(default_factory=list)
    vitesse_mm_s: float = 0.0
    arret: str = "champ coupé en fin de mission"

    @property
    def taux_reussite(self):
        return self.objets_deposes / self.objets_cibles if self.objets_cibles else 1.0

    def resume(self):
        return {
            "mission": self.mission, "duree_s": round(self.duree_s, 1),
            "duree_active_s": round(self.duree_active_s, 1), "distance_mm": round(self.distance_mm, 1),
            "pauses_refroidissement": self.pauses, "objets_cibles": self.objets_cibles,
            "objets_deposes": self.objets_deposes, "objets_manques": self.objets_manques,
            "taux_reussite": round(self.taux_reussite, 3), "mesures": self.mesures,
            "vitesse_mm_s": round(self.vitesse_mm_s, 2), "arret": self.arret,
        }


class Simulateur:
    def __init__(self, mission, outils=None, catalogue=FICHIER_CATALOGUE, graine=None, facteur_prise=1.0):
        self.m = mission
        self.outils = outils or outils_par_id()
        self.r = Rapport(mission["id"], mission["titre"])
        self.r.avertissements = verifier(mission, self.outils)
        self.outil = dict(self.outils[mission["outil"]])
        self.outil["taux_prise"] = min(1.0, self.outil["taux_prise"] * facteur_prise)
        self.pat = None
        if mission["corps"].get("patineur"):
            # Patineur de surface (GER, scripts/patineur.py) : tiré par gradient, une paire à la fois ;
            # le peigne fait partie du patineur, sa traînée est déjà dans le modèle.
            import patineur as P
            self.pat = P.Patineur()
            pct = float(mission["commande"]["gradient"]) * 100
            self.vx = self.pat.vitesse_limite(self.pat.force_grad(pct)) * 1000
            self.vy = self.pat.vitesse_limite(self.pat.force_grad(pct * RAPPORT_GRAD_Y)) * 1000
            self.t_glissade = {"x": self.pat.glissade(self.vx / 1000)[0], "y": self.pat.glissade(self.vy / 1000)[0]}
            self.d2_grad = min(1.0, float(mission["commande"]["champ_mT"]) / calibration_mT(mission)
                               + pct / 100) ** 2
            self.v = self.vx
        else:
            robot = robot_catalogue(mission["corps"]["robot"], catalogue)
            self.v = vitesse_corps_mm_s(mission, robot) * self.outil["facteur_vitesse"]
        self.r.vitesse_mm_s = self.v
        a = mission["arene"]
        self.L, self.H = float(a["largeur_mm"]), float(a["hauteur_mm"])
        self.depot = a.get("depot")                       # [x0, y0, x1, y1]
        self.puits = {k: tuple(v) for k, v in a.get("puits", {}).items()}
        self.x, self.y = map(float, a.get("depart", [self.L / 2, self.H / 2]))
        self.r.trajectoire.append((self.x, self.y))
        self.hasard = random.Random(mission.get("graine", 1) if graine is None else graine)
        champ = float(mission["commande"]["champ_mT"])
        self.calib = calibration_mT(mission)
        self.q_eq_fixe = TAU_THERMIQUE_S * (champ / self.calib) ** 2     # charge en régime établi
        self.q_eq = self.q_eq_fixe * PART_TOURNANT                               # en champ tournant
        self.q = 0.0
        self.charge: list[Objet] = []
        self.courant: Objet | None = None
        self.objets = self._placer_objets(mission.get("objets", []))
        self.r.objets_cibles = sum(1 for o in self.objets if self._est_cible(o))

    # -- objets
    def _placer_objets(self, groupes):
        objets = []
        for g in groupes:
            zone = g.get("zone", [0, 0, self.L, self.H])
            if "positions" in g:
                positions = [tuple(p) for p in g["positions"]]
            else:
                positions = [(self.hasard.uniform(zone[0], zone[2]), self.hasard.uniform(zone[1], zone[3]))
                             for _ in range(int(g["nombre"]))]
            for i, (x, y) in enumerate(positions):
                objets.append(Objet(f"{g['type']}-{i + 1}", g["type"], x, y, dict(g.get("proprietes", {}))))
        return objets

    def _est_cible(self, o):
        cible = self.m.get("cible")
        if not cible:
            return False
        if o.type != cible.get("type"):
            return False
        return all(o.props.get(k) == v for k, v in cible.get("filtre", {}).items())

    def _dans_depot(self, x, y):
        if not self.depot:
            return False
        x0, y0, x1, y1 = self.depot
        return x0 <= x <= x1 and y0 <= y <= y1

    # -- temps et chaleur
    def _actif(self, dt, fixe=False, d2=None):
        """Temps passé avec le champ allumé, avec la même équation de charge que le firmware.

        fixe=True : champ fixe (HOLD), une bobine porte tout ; sinon champ tournant.
        Si la charge atteint le seuil de coupure, le firmware coupe le champ : on attend
        qu'elle redescende au seuil de reprise (300 x ln 2 ≈ 208 s depuis 240), puis on repart."""
        q_eq = self.q_eq_fixe if fixe else self.q_eq
        if d2 is not None:
            q_eq = TAU_THERMIQUE_S * d2
        while dt > 1e-12:
            if q_eq > SEUIL_COUPURE and self.q < SEUIL_COUPURE:
                t_coupure = TAU_THERMIQUE_S * math.log((q_eq - self.q) / (q_eq - SEUIL_COUPURE))
            else:
                t_coupure = math.inf          # la charge plafonne sous le seuil
            pas = min(dt, t_coupure)
            self.q = q_eq + (self.q - q_eq) * math.exp(-pas / TAU_THERMIQUE_S)
            self.r.duree_s += pas
            self.r.duree_active_s += pas
            dt -= pas
            if pas == t_coupure:
                self.q = SEUIL_COUPURE
                attente = TAU_THERMIQUE_S * math.log(SEUIL_COUPURE / SEUIL_REPRISE)
                self.r.pauses += 1
                self.r.duree_s += attente
                self.q = SEUIL_REPRISE
                self.r.journal.append(f"coupure thermique du firmware, reprise après {attente:.0f} s")

    def _inactif(self, dt):
        self.r.duree_s += dt
        self.q *= math.exp(-dt / TAU_THERMIQUE_S)

    # -- déplacements
    def _resoudre_cible(self, vers):
        if isinstance(vers, (list, tuple)):
            return float(vers[0]), float(vers[1])
        if vers == "objet":
            if self.courant is None:
                raise MissionInvalide("'aller vers objet' hors d'une boucle pour_chaque")
            return self.courant.x, self.courant.y
        if vers == "@destination":
            if self.courant is None or "destination" not in self.courant.props:
                raise MissionInvalide("'@destination' demande un objet courant qui a une destination")
            return self._resoudre_cible(self._dest(self.courant))
        if vers == "depot_proche":
            if not self.depot:
                raise MissionInvalide("aucune zone de dépôt dans l'arène")
            x0, y0, x1, y1 = self.depot
            return min(max(self.x, x0 + 1), x1 - 1), min(max(self.y, y0 + 1), y1 - 1)
        if vers == "depot":
            if not self.depot:
                raise MissionInvalide("aucune zone de dépôt dans l'arène")
            x0, y0, x1, y1 = self.depot
            return (x0 + x1) / 2, (y0 + y1) / 2
        if isinstance(vers, str) and vers.startswith("puits:"):
            nom = vers.split(":", 1)[1]
            if nom not in self.puits:
                raise MissionInvalide(f"puits inconnu : {nom}")
            return self.puits[nom]
        raise MissionInvalide(f"destination inconnue : {vers!r}")

    @staticmethod
    def _dest(o):
        d = o.props["destination"]
        return d if isinstance(d, (list, tuple)) else "puits:" + d

    def _bien_place(self, o):
        if self._dans_depot(o.x, o.y):
            return True
        if "destination" in o.props:
            dx, dy = self._resoudre_cible(self._dest(o))
            return math.hypot(dx - o.x, dy - o.y) <= TOLERANCE_ARRIVEE_MM
        return False

    def _aller(self, x, y):
        x = min(max(x, 0.0), self.L)
        y = min(max(y, 0.0), self.H)
        if self.pat is not None:
            self._aller_patineur(x, y)
            return
        d = math.hypot(x - self.x, y - self.y)
        if d > TOLERANCE_ARRIVEE_MM:
            self._actif(d / self.v)
            self.r.distance_mm += d
        self.x, self.y = x, y
        for o in self.charge:
            o.x, o.y = x, y
        self.r.trajectoire.append((x, y))

    # -- gestes
    def executer(self):
        self._suite(self.m["gestes"])
        if self.charge:
            self.r.journal.append(f"{len(self.charge)} objet(s) encore portés à la fin")
        self.r.objets_deposes = sum(1 for o in self.objets if self._est_cible(o) and o.etat == "depose")
        self.r.objets_manques = sum(1 for o in self.objets if self._est_cible(o) and o.etat != "depose")
        duree_max = self.m["commande"].get("duree_max_s")
        if duree_max and self.r.duree_s > duree_max:
            self.r.avertissements.append(f"durée {self.r.duree_s:.0f} s au-delà du maximum prévu ({duree_max} s)")
        return self.r

    def _suite(self, gestes):
        for g in gestes:
            getattr(self, "_g_" + g["geste"])(g)

    def _g_aller(self, g):
        self._aller(*self._resoudre_cible(g["vers"]))

    def _aller_patineur(self, x, y):
        """Un axe à la fois (GRAD X± puis Y±) ; le gradient est coupé une glissade avant
        l'arrivée, le patineur finit en roue libre (champ de gradient éteint)."""
        for axe, cible in (("x", (x, self.y)), ("y", (x, y))):
            d = math.hypot(cible[0] - self.x, cible[1] - self.y)
            if d <= TOLERANCE_ARRIVEE_MM:
                if d > 0:                      # déjà sur place : on recale sans bouger
                    self.x, self.y = cible
                    if self.r.trajectoire:
                        self.r.trajectoire[-1] = cible
                continue
            v = self.vx if axe == "x" else self.vy
            self._actif(d / v, d2=self.d2_grad)
            self._inactif(self.t_glissade[axe])
            self.r.distance_mm += d
            self.x, self.y = cible
            for o in self.charge:
                o.x, o.y = cible
            self.r.trajectoire.append(cible)

    def _vitesse_traction(self, pct, axe):
        force = FORCE_GRAD_X_MN * pct * (RAPPORT_GRAD_Y if axe == "y" else 1.0)
        utile = force - FROTTEMENT_FOND_MN
        if utile <= 0:
            raise MissionInvalide(f"gradient trop faible sur {axe} : force {force:.1f} mN sous le frottement du fond")
        if "glyc" in str(self.m["arene"].get("liquide", "")).lower():
            return VITESSE_GRAD_GLYCERINE * utile / FORCE_GRAD_X_MN
        return VITESSE_GRAD_PEU_VISQUEUX * min(1.0, utile / (FORCE_GRAD_X_MN - FROTTEMENT_FOND_MN))

    def _g_tirer(self, g):
        """Traction en ligne droite par gradient (GRAD X+|X-|Y+|Y-) : un axe à la fois,
        seulement dans la zone utile de ±10 mm autour du centre du bac (centré sur le banc)."""
        x, y = self._resoudre_cible(g["vers"])
        cx, cy = self.L / 2, self.H / 2
        for px_, py_ in ((self.x, self.y), (x, y)):
            if abs(px_ - cx) > ZONE_GRAD_MM + 1e-9 or abs(py_ - cy) > ZONE_GRAD_MM + 1e-9:
                raise MissionInvalide(f"'tirer' hors de la zone utile du gradient (±{ZONE_GRAD_MM:g} mm autour du centre)")
        pct = float(g.get("gradient", 0.5))
        champ = float(self.m["commande"]["champ_mT"])
        # Firmware : commun = min(B/calib, 1 - part), d1 = commun + part ; au-delà de 1,
        # c'est le champ d'orientation qui est réduit, le gradient reste entier.
        d2 = min(1.0, champ / self.calib + pct) ** 2
        for axe, cible in (("x", (x, self.y)), ("y", (x, y))):
            d = math.hypot(cible[0] - self.x, cible[1] - self.y)
            if d <= TOLERANCE_ARRIVEE_MM:
                continue
            self._actif(d / self._vitesse_traction(pct, axe), d2=d2)
            self.r.distance_mm += d
            self.x, self.y = cible
            for o in self.charge:
                o.x, o.y = cible
            self.r.trajectoire.append(cible)

    def _g_points_de_passage(self, g):
        for p in g["points"]:
            self._aller(*p)
        self.r.journal.append(f"{len(g['points'])} points de passage franchis")

    def _g_attendre(self, g):
        self._inactif(float(g["duree_s"]))

    def _g_saisir(self, g):
        if self.courant is None or self.courant.etat != "libre":
            raise MissionInvalide("'saisir' sans objet libre courant")
        if len(self.charge) >= self.outil["capacite"]:
            raise MissionInvalide("outil déjà plein")
        essais = int(g.get("essais_max", 3))
        for _ in range(essais):
            self._actif(self.outil["duree_prise_s"])           # alignement en roulant
            self._actif(DUREE_BASCULE_S, fixe=True)             # serrer : champ fixe
            if self.hasard.random() < self.outil["taux_prise"]:
                self.courant.etat = "porte"
                self.charge.append(self.courant)
                return
            # léger recul et nouvel essai
            self._actif(1.0 / self.v)
        self.courant.etat = "manque"
        self.r.journal.append(f"{self.courant.nom} manqué après {essais} essais")

    def _g_lacher(self, g):
        self._actif(DUREE_BASCULE_S, fixe=True)
        for o in self.charge:
            o.x, o.y = self.x, self.y
            o.etat = "depose" if self._bien_place(o) else "libre"
        self.charge = []

    def _g_agiter(self, g):
        self._actif(float(g["duree_s"]))
        self.r.journal.append(f"agitation {g['duree_s']} s à {g.get('f_hz', 2)} Hz en ({self.x:.0f}, {self.y:.0f})")

    def _g_mesurer(self, g):
        # Le champ est coupé pendant la lecture de couleur à la caméra.
        self._inactif(float(g.get("duree_s", 5)))
        lieu = next((k for k, p in self.puits.items() if math.hypot(p[0] - self.x, p[1] - self.y) < 2), None)
        self.r.mesures.append({"capteur": g.get("capteur", "couleur"), "lieu": lieu,
                               "t_s": round(self.r.duree_s, 1)})

    def _g_pour_chaque(self, g):
        candidats = [o for o in self.objets if o.type == g["objets"] and o.etat == "libre"
                     and all(o.props.get(k) == v for k, v in g.get("filtre", {}).items())]
        while candidats:
            if g.get("ordre", "plus_proche") == "plus_proche":
                candidats.sort(key=lambda o: math.hypot(o.x - self.x, o.y - self.y))
            self.courant = candidats.pop(0)
            self._suite(g["faire"])
            self.courant = None

    def _g_balayer(self, g):
        """Balayage en allers-retours vers le dépôt : la lame emporte ce qu'elle croise, jusqu'à sa capacité."""
        if not self.depot:
            raise MissionInvalide("balayer demande une zone de dépôt")
        x0, y0, x1, y1 = self.depot
        largeur = self.outil["largeur_mm"]
        voies = max(1, math.ceil(self.L / largeur))
        types = set(g.get("objets", [])) or None
        for i in range(voies):
            xv = min(self.L, (i + 0.5) * largeur)
            self._aller(xv, self.H)                       # haut du bac
            for _ in range(int(g.get("passes", 1))):
                portes = []
                for o in self.objets:
                    if o.etat != "libre" or (types and o.type not in types):
                        continue
                    if abs(o.x - xv) <= largeur / 2 and len(portes) < self.outil["capacite"]:
                        if self.hasard.random() < self.outil["taux_prise"]:
                            portes.append(o)
                self._aller(xv, (y0 + y1) / 2)            # descend vers la bande de dépôt
                for o in portes:
                    o.x, o.y = xv, (y0 + y1) / 2
                    o.etat = "depose" if self._dans_depot(o.x, o.y) else "libre"
                self._aller(xv, self.H)
        self.r.journal.append(f"balayage en {voies} voies de {largeur} mm")


def simuler(mission, **kw):
    return Simulateur(mission, **kw).executer()


def simuler_repete(mission, n=50, **kw):
    """Moyenne sur n tirages de hasard (prises ratées, positions) : plus honnête qu'un seul essai.

    facteur_prise=0.5 donne le scénario pessimiste (outil deux fois moins fiable que prévu)."""
    res = [Simulateur(mission, graine=i + 1, **kw).executer() for i in range(n)]
    taux = sorted(r.taux_reussite for r in res)
    durees = sorted(r.duree_s for r in res)
    return {
        "taux_moyen": sum(taux) / n, "taux_p10": taux[int(0.1 * (n - 1))],
        "duree_mediane_s": durees[n // 2], "duree_p90_s": durees[int(0.9 * (n - 1))],
    }


# --------------------------------------------------------------------------- défi

CHAMPS_IMPOSES = ("arene", "objets", "cible", "graine", "exigences")


def verifier_exigences(mission, rapport):
    """Exigences de qualité d'une épreuve : durées minimales d'agitation et de mesure, lieux à mesurer."""
    ex = mission.get("exigences") or {}
    if "corps" in ex and mission["corps"]["robot"] not in ex["corps"]:
        raise MissionInvalide(f"corps {mission['corps']['robot']} non autorisé (au choix : {', '.join(ex['corps'])})")
    for g in _gestes_a_plat(mission["gestes"]):
        if g["geste"] == "agiter" and float(g["duree_s"]) < ex.get("agiter_min_s", 0):
            raise MissionInvalide(f"agitation de {g['duree_s']} s : l'épreuve exige au moins {ex['agiter_min_s']} s")
        if g["geste"] == "saisir" and "essais_max" in ex and int(g.get("essais_max", 3)) > ex["essais_max"]:
            raise MissionInvalide(f"{g.get('essais_max')} essais de prise : l'épreuve en autorise au plus {ex['essais_max']}")
        if g["geste"] == "mesurer" and float(g.get("duree_s", 5)) < ex.get("mesurer_min_s", 0):
            raise MissionInvalide(f"mesure de {g.get('duree_s', 5)} s : l'épreuve exige au moins {ex['mesurer_min_s']} s")
    manquants = set(ex.get("mesures", [])) - {m["lieu"] for m in rapport.mesures}
    if manquants:
        raise MissionInvalide(f"mesures manquantes : {', '.join(sorted(manquants))}")


def conforme_a_l_epreuve(mission, epreuve):
    """Une copie rendue pour un défi doit garder le bac, les objets et la cible de l'épreuve."""
    for cle in CHAMPS_IMPOSES:
        if mission.get(cle) != epreuve.get(cle):
            raise MissionInvalide(f"le champ {cle!r} diffère de l'épreuve : seuls l'outil, le corps, la commande et les gestes sont libres")
    duree_max = epreuve["commande"].get("duree_max_s")
    if duree_max and mission["commande"].get("duree_max_s") != duree_max:
        raise MissionInvalide("la durée maximale est fixée par l'épreuve")


def points(stats, duree_reference_s):
    """Note sur 1000 : 600 pour la réussite moyenne, 200 pour la robustesse (outil 2 fois
    moins fiable), 200 pour la rapidité. Rapidité = t_ref / (t_ref + t) : la solution de
    l'épreuve (t = t_ref) en a la moitié, une copie deux fois plus rapide les deux tiers."""
    t = stats["duree_mediane_s"]
    rapidite = duree_reference_s / (duree_reference_s + t) if duree_reference_s > 0 else 0.0
    return round(600 * stats["taux_moyen"] + 200 * stats["taux_pessimiste"] + 200 * rapidite)


def classement(fichiers, epreuve, outils=None, n=50):
    """Classe les copies d'un défi ; une copie refusée a 0 point et la raison du refus."""
    outils = outils or outils_par_id()
    t_ref = simuler_repete(epreuve, n=n, outils=outils)["duree_mediane_s"]
    lignes = []
    for f in fichiers:
        m = charger_json(f)
        try:
            conforme_a_l_epreuve(m, epreuve)
            verifier_exigences(m, Simulateur(m, outils=outils).executer())
            stats = simuler_repete(m, n=n, outils=outils)
            stats["taux_pessimiste"] = simuler_repete(m, n=n, outils=outils, facteur_prise=0.5)["taux_moyen"]
            lignes.append({"copie": os.path.basename(f), "points": points(stats, t_ref),
                           "reussite": stats["taux_moyen"], "pessimiste": stats["taux_pessimiste"],
                           "duree_mediane_s": stats["duree_mediane_s"], "refus": ""})
        except MissionInvalide as e:
            lignes.append({"copie": os.path.basename(f), "points": 0, "reussite": 0.0, "pessimiste": 0.0,
                           "duree_mediane_s": 0.0, "refus": str(e)})
    return sorted(lignes, key=lambda l: -l["points"])


# --------------------------------------------------------------------------- sorties

COULEURS = {"verte": "#2e7d32", "rouge": "#c62828", "bleue": "#1565c0", "jaune": "#f9a825"}


def svg(mission, rapport, simulateur=None, echelle=6.0):
    a = mission["arene"]
    L, H = a["largeur_mm"], a["hauteur_mm"]
    echelle = max(echelle, 640.0 / L)
    W, Hh = L * echelle, H * echelle
    def px(x, y):
        return x * echelle, (H - y) * echelle
    lignes = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {Hh + 44:.0f}" font-family="sans-serif" font-size="13">',
              f'<rect x="0" y="0" width="{W:.0f}" height="{Hh:.0f}" fill="#f4f8fb" stroke="#555"/>']
    if a.get("depot"):
        x0, y0, x1, y1 = a["depot"]
        X0, Y1 = px(x0, y1)
        lignes.append(f'<rect x="{X0:.1f}" y="{Y1:.1f}" width="{(x1 - x0) * echelle:.1f}" height="{(y1 - y0) * echelle:.1f}" fill="#c8e6c9" stroke="#2e7d32"/>')
    for nom, (x, y) in a.get("puits", {}).items():
        X, Y = px(x, y)
        lignes.append(f'<circle cx="{X:.1f}" cy="{Y:.1f}" r="{3 * echelle:.1f}" fill="#fff3e0" stroke="#ef6c00"/>'
                      f'<text x="{X:.1f}" y="{Y - 3.5 * echelle:.1f}" text-anchor="middle">{nom}</text>')
    pts = " ".join(f"{px(x, y)[0]:.1f},{px(x, y)[1]:.1f}" for x, y in rapport.trajectoire)
    lignes.append(f'<polyline points="{pts}" fill="none" stroke="#1565c0" stroke-width="1.5" stroke-opacity="0.7"/>')
    if simulateur:
        for o in simulateur.objets:
            if (o.x0, o.y0) != (o.x, o.y):
                X0, Y0 = px(o.x0, o.y0)
                lignes.append(f'<circle cx="{X0:.1f}" cy="{Y0:.1f}" r="{0.8 * echelle:.1f}" fill="none" stroke="#9e9e9e" stroke-dasharray="2 2"/>')
            X, Y = px(o.x, o.y)
            c = COULEURS.get(o.props.get("couleur"), "#616161")
            contour = "#000" if o.etat == "depose" else ("#c62828" if o.etat == "manque" else "none")
            lignes.append(f'<circle cx="{X:.1f}" cy="{Y:.1f}" r="{0.8 * echelle:.1f}" fill="{c}" stroke="{contour}"/>')
    X, Y = px(*rapport.trajectoire[0])
    lignes.append(f'<rect x="{X - 4:.1f}" y="{Y - 4:.1f}" width="8" height="8" fill="#000"/>')
    lignes.append(f'<text x="4" y="{Hh + 17:.0f}" font-weight="bold">{mission["titre"]}</text>')
    lignes.append(f'<text x="4" y="{Hh + 36:.0f}">simulation : {rapport.duree_s:.0f} s, '
                  f'{rapport.objets_deposes}/{rapport.objets_cibles} objets, {rapport.pauses} pause(s), '
                  f'{rapport.distance_mm:.0f} mm parcourus</text>')
    lignes.append("</svg>")
    return "\n".join(lignes)


# --------------------------------------------------------------------------- banc réel

SEQ_MAX, SEQ_DUREE_MAX_MS = 32, 10 * 60 * 1000   # limites de SEQ dans le firmware champ_tournant


def sequence_banc(mission, rapport, tolerance_deg=2.0):
    """Traduit les déplacements simulés en blocs SEQ pour le firmware (boucle ouverte).

    Chaque tronçon de la trajectoire devient une étape « SEQ ADD lacet 0 f B durée » : lacet = cap
    dans le plan des bobines (0° = +x, 90° = +y), durée = longueur / vitesse simulée. Les tronçons
    alignés sont fusionnés. Un bloc respecte les limites du firmware (32 étapes, 10 min) ; au-delà,
    la mission est coupée en plusieurs blocs à envoyer l'un après l'autre.
    Les gestes d'outil (serrer, lâcher, agiter, mesurer) restent à faire à la main ou par le pilote
    automatique : ce bloc ne contient que les trajets. Sans caméra, la dérive s'accumule ;
    pour une vraie mission, préférer controle/pilote_auto (boucle fermée)."""
    if mission.get("corps", {}).get("patineur"):
        return _sequence_patineur(mission, rapport)
    v = rapport.vitesse_mm_s
    if v <= 0:
        raise MissionInvalide("vitesse nulle : rien à traduire")
    f = float(mission["commande"].get("frequence_Hz", 2))
    b = float(mission["commande"]["champ_mT"])
    troncons = []
    for (x0, y0), (x1, y1) in zip(rapport.trajectoire, rapport.trajectoire[1:]):
        d = math.hypot(x1 - x0, y1 - y0)
        if d <= 1e-9:
            continue
        cap = math.degrees(math.atan2(y1 - y0, x1 - x0)) % 360
        if troncons and abs((cap - troncons[-1][0] + 180) % 360 - 180) <= tolerance_deg:
            troncons[-1][1] += d
        else:
            troncons.append([cap, d])
    etapes = []
    for cap, d in troncons:
        ms = max(1, round(d / v * 1000))
        while ms > 0:
            part = min(ms, SEQ_DUREE_MAX_MS)
            etapes.append([(f"SEQ ADD {cap:.1f} 0 {f:g} {b:g} {part}", part)])
            ms -= part
    return _empaqueter(etapes)


def _empaqueter(groupes):
    """Range des groupes d'étapes [(ligne, ms), ...] en blocs « SEQ CLEAR … SEQ RUN » qui
    respectent les limites du firmware (32 étapes, 10 min). Un groupe (traction + roue libre)
    n'est jamais coupé entre deux blocs."""
    blocs, bloc, total = [], [], 0
    for groupe in groupes:
        ms = sum(m for _, m in groupe)
        if bloc and (len(bloc) + len(groupe) > SEQ_MAX or total + ms > SEQ_DUREE_MAX_MS):
            blocs.append(bloc)
            bloc, total = [], 0
        bloc.extend(ligne for ligne, _ in groupe)
        total += ms
    if bloc:
        blocs.append(bloc)
    return [["SEQ CLEAR"] + bl + ["SEQ RUN"] for bl in blocs]


DUREE_POUSSEE_MIN_MS = 50     # poussée la plus courte envoyée au banc, même pour un petit pas


def _sequence_patineur(mission, rapport):
    """Patineur de surface (GER) : chaque tronçon, toujours parallèle à un axe, devient
    « SEQ GRAD X+|X-|Y+|Y- <%> <mT> <ms> » suivi de « SEQ PAUSE <ms> » (roue libre, champ nul).
    La traction s'arrête une glissade avant la cible (scripts/patineur.py) ; <mT> est le champ
    d'orientation de la mission (commande.champ_mT). Firmware : PR 41 (SEQ GRAD, SEQ PAUSE)."""
    sim = Simulateur(mission)
    pct = round(float(mission["commande"]["gradient"]) * 100, 1)
    pct_txt = f"{max(pct, GRAD_MIN_PATINEUR * 100):g}"
    orient = float(mission["commande"]["champ_mT"])
    glisse = {a: sim.pat.glissade(v / 1000) for a, v in (("x", sim.vx), ("y", sim.vy))}
    groupes = []
    for (x0, y0), (x1, y1) in zip(rapport.trajectoire, rapport.trajectoire[1:]):
        dx, dy = x1 - x0, y1 - y0
        if math.hypot(dx, dy) <= 1e-9:
            continue
        if abs(dx) > 1e-6 and abs(dy) > 1e-6:
            raise MissionInvalide("patineur : tronçon en diagonale, le gradient tire sur un seul axe à la fois")
        axe = "x" if abs(dx) > 1e-6 else "y"
        d = abs(dx) if axe == "x" else abs(dy)
        sens = ("X" if axe == "x" else "Y") + ("+" if (dx if axe == "x" else dy) > 0 else "-")
        v = sim.vx if axe == "x" else sim.vy
        t_glisse_s, d_glisse_mm = glisse[axe][0], glisse[axe][1] * 1000
        ms = max(DUREE_POUSSEE_MIN_MS, round(max(d - d_glisse_mm, 0.0) / v * 1000))
        pause = max(1, round(t_glisse_s * 1000))
        groupe = []
        while ms > 0:                       # une traction plus longue que 10 min est découpée
            part = min(ms, SEQ_DUREE_MAX_MS - pause)
            groupe.append((f"SEQ GRAD {sens} {pct_txt} {orient:g} {part}", part))
            ms -= part
        groupe.append((f"SEQ PAUSE {pause}", pause))
        groupes.append(groupe)
    return _empaqueter(groupes)


def lister_missions(dossier=DOSSIER_MISSIONS):
    return sorted(os.path.join(dossier, f) for f in os.listdir(dossier) if f.endswith(".json"))


def rapport_markdown(lignes):
    out = ["# Résultats des missions NU-1 (simulation)", "",
           "Généré par `python scripts/missions.py --svg humanite/resultats --rapport humanite/resultats/README.md`.",
           "Chiffres simulés avec des taux de prise ESTIMÉS (humanite/outils.json), moyenne sur 50 tirages : "
           "ce sont des objectifs à vérifier sur le banc, pas des mesures.", "",
           "Colonne « outil 2 fois moins fiable » : même mission avec des taux de prise divisés par deux.", "",
           "| Mission | Besoin | Outil | Vitesse (mm/s) | Réussite moyenne | Réussite (pire 10 %) | Outil 2 fois moins fiable | Durée médiane | Pauses | Dessin |",
           "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for m, r, stats in lignes:
        out.append(f"| {m['titre']} | {m['besoin']} | {m['outil']} | {r.vitesse_mm_s:.1f} | "
                   f"{stats['taux_moyen'] * 100:.0f} % | {stats['taux_p10'] * 100:.0f} % | {stats['taux_pessimiste'] * 100:.0f} % | "
                   f"{stats['duree_mediane_s'] / 60:.1f} min | {r.pauses} | [svg]({m['id']}.svg) |")
    return "\n".join(out) + "\n"


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("missions", nargs="*", help="fichiers mission (défaut : humanite/missions/*.json)")
    p.add_argument("--svg", help="dossier où écrire un SVG par mission")
    p.add_argument("--rapport", help="fichier Markdown de synthèse")
    p.add_argument("--json", action="store_true", help="afficher les résultats en JSON")
    p.add_argument("--outils", default=FICHIER_OUTILS, help="fichier d'outils (copie recalée sur vos mesures)")
    p.add_argument("--epreuve", help="défi NU-1 : classe les missions données comme copies de cette épreuve")
    p.add_argument("--seq", action="store_true", help="afficher les blocs SEQ à envoyer au banc (trajets, boucle ouverte)")
    a = p.parse_args(argv)
    fichiers = a.missions or lister_missions()
    outils = outils_par_id(a.outils)
    if a.epreuve:
        for rang, l in enumerate(classement(fichiers, charger_json(a.epreuve), outils), 1):
            detail = f"refusée : {l['refus']}" if l["refus"] else (
                f"réussite {l['reussite'] * 100:.0f} %, pessimiste {l['pessimiste'] * 100:.0f} %, "
                f"{l['duree_mediane_s']:.0f} s")
            print(f"{rang:>2}. {l['copie']:<32} {l['points']:>4} pts  {detail}")
        return 0
    lignes, code = [], 0
    for f in fichiers:
        m = charger_json(f)
        try:
            sim = Simulateur(m, outils=outils)
            r = sim.executer()
        except MissionInvalide as e:
            print(f"REFUSÉE {os.path.basename(f)} : {e}", file=sys.stderr)
            code = 1
            continue
        stats = simuler_repete(m, outils=outils)
        stats["taux_pessimiste"] = simuler_repete(m, outils=outils, facteur_prise=0.5)["taux_moyen"]
        lignes.append((m, r, stats))
        if a.json:
            print(json.dumps({**r.resume(), **{k: round(v, 3) for k, v in stats.items()}}, ensure_ascii=False))
        else:
            print(f"{m['id']:<28} {r.duree_s / 60:5.1f} min  {r.objets_deposes}/{r.objets_cibles} objets  "
                  f"réussite moyenne {stats['taux_moyen'] * 100:3.0f} % (pessimiste {stats['taux_pessimiste'] * 100:3.0f} %)  pauses {r.pauses}")
            for av in r.avertissements:
                print(f"  attention : {av}")
        if a.seq:
            blocs = sequence_banc(m, r)
            for k, bl in enumerate(blocs, 1):
                print(f"# {m['id']} : bloc {k}/{len(blocs)}")
                print("\n".join(bl))
        if a.svg:
            os.makedirs(a.svg, exist_ok=True)
            with open(os.path.join(a.svg, m["id"] + ".svg"), "w", encoding="utf-8") as fo:
                fo.write(svg(m, r, sim))
    if a.rapport and lignes:
        with open(a.rapport, "w", encoding="utf-8") as fo:
            fo.write(rapport_markdown(lignes))
    return code


if __name__ == "__main__":
    sys.exit(main())
