"""Évitement d'obstacles (v0.8) : chemin libre, robot simulé amené à la cible sans collision."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "controle", "pilote_auto"))
from chemin import gonfler, planifier, Navigateur, obstacles_depuis_image, _libre_segment


def labyrinthe():
    g = np.zeros((200, 300), dtype=bool)
    g[0:140, 100:110] = True          # mur qui descend du haut
    g[60:200, 190:200] = True         # mur qui monte du bas
    return g


def test_gonfler_epaissit_d_un_rayon():
    g = np.zeros((50, 50), dtype=bool); g[25, 25] = True
    G = gonfler(g, 5)
    assert G[25, 30] and G[20, 25] and not G[25, 31] and not G[19, 19]


def test_chemin_contourne_les_murs():
    g = gonfler(labyrinthe(), 8)
    pts = planifier(g, (30, 100), (270, 100))
    assert pts[0] == (30, 100) and pts[-1] == (270, 100)
    assert 3 <= len(pts) <= 8, "chemin simplifié : quelques virages seulement"
    for a, b in zip(pts, pts[1:]):
        assert _libre_segment(g, a, b)


def test_pas_de_chemin():
    g = np.zeros((100, 100), dtype=bool); g[:, 50:55] = True
    assert planifier(g, (10, 50), (90, 50)) is None
    assert planifier(g, (10, 50), (52, 50)) is None      # cible dans l'obstacle


def test_obstacles_depuis_image_sans_le_robot():
    img = np.full((100, 100), 200.0)
    img[10:90, 70:75] = 30                                # mur
    yy, xx = np.mgrid[0:100, 0:100]
    img[(xx - 20) ** 2 + (yy - 50) ** 2 < 25] = 30        # robot
    m = obstacles_depuis_image(img, (20, 50), 5)
    assert m[50, 72] and not m[50, 20]


def simuler(nav, depart, murs, etapes=4000, v_par_hz=0.25):
    x, y = depart; on = False; ang = 0.0; f = 0.0; trace = [(x, y)]
    for _ in range(etapes):
        for c in nav.commandes((x, y)):
            m = c.split()
            if m[0] == "ON": on = True
            elif m[0] == "OFF": on = False
            elif m[0] == "DIR": ang = math.radians(float(m[1]))
            elif m[0] == "F": f = float(m[1])
        if on:
            x += v_par_hz * f * math.cos(ang); y -= v_par_hz * f * math.sin(ang)
            trace.append((x, y))
        if nav.arrive:
            break
    return (x, y), trace


def test_robot_simule_arrive_sans_collision():
    murs = labyrinthe()
    nav = Navigateur(gonfler(murs, 10), (270, 100), rayon_passage=8, f_croisiere=20, f_approche=5)
    fin, trace = simuler(nav, (30, 100), murs)
    assert nav.arrive and math.hypot(fin[0] - 270, fin[1] - 100) < 10
    assert all(not murs[int(round(y)), int(round(x))] for x, y in trace), "le robot a touché un mur"


def test_replanifie_apres_une_poussee():
    murs = labyrinthe()
    nav = Navigateur(gonfler(murs, 10), (270, 100), rayon_passage=8, ecart_max=25)
    nav.commandes((30, 100))
    assert nav.replanifications == 1
    nav.commandes((40, 185))                               # le robot a dérivé loin du chemin
    assert nav.replanifications == 2
