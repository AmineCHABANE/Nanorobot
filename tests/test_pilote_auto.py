"""Le pilote automatique doit trouver le robot, l'amener à la cible et couper le champ à l'arrivée."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "controle", "pilote_auto"))
from pilote_auto import detecter, Regulateur

def image(x, y, rayon=6, bruit=3.0, poussieres=True, graine=0):
    rng = np.random.default_rng(graine)
    img = 200 + rng.normal(0, bruit, (240, 320))
    yy, xx = np.mgrid[0:240, 0:320]
    img[(xx - x) ** 2 + (yy - y) ** 2 < rayon ** 2] = 40
    if poussieres:
        for _ in range(3):
            px, py = rng.integers(0, 320), rng.integers(0, 240); img[py, px] = 60
    return img

def test_detection_precise_malgre_le_bruit():
    for x, y in [(50, 60), (160, 120), (300, 220)]:
        pos = detecter(image(x, y, graine=x))
        assert pos and math.hypot(pos[0] - x, pos[1] - y) < 1.5

def test_pas_de_robot_pas_de_detection():
    rng = np.random.default_rng(1)
    assert detecter(200 + rng.normal(0, 3, (240, 320))) is None

def test_boucle_fermee_atteint_la_cible_et_coupe():
    """Simulation : le robot nage dans la direction commandée à la vitesse liée à la fréquence."""
    cible = (250.0, 60.0); reg = Regulateur(cible)
    x, y = 40.0, 200.0; actif = False; angle = 0.0; f = 0.0; dt = 0.05
    pixels_par_hz_s = 0.6                       # 1 Hz -> 0,6 pixel/s (environ 7 µm/tour, 12 µm/pixel)
    journal = []
    for _ in range(4000):
        for c in reg.commandes(detecter(image(x, y, graine=int(x * 7 + y)))):
            journal.append(c); mot = c.split()
            if mot[0] == "ON": actif = True
            elif mot[0] == "SENS": pass
            elif mot[0] == "OFF": actif = False
            elif mot[0] == "DIR": angle = math.radians(float(mot[1]))
            elif mot[0] == "F": f = float(mot[1])
        if actif:
            x += pixels_par_hz_s * f * math.cos(angle) * dt
            y -= pixels_par_hz_s * f * math.sin(angle) * dt
        if not actif and journal and journal[-1] == "OFF":
            break
    assert math.hypot(x - cible[0], y - cible[1]) < reg.rayon + 1
    assert journal[-1] == "OFF" and not actif
    assert journal.count("ON") == 1, "un seul démarrage, pas d'oscillation marche/arrêt"

def test_robot_perdu_coupe_le_champ():
    reg = Regulateur((100, 100))
    reg.commandes((10, 10))
    assert reg.commandes(None) == ["OFF"]


def test_camera_tournee_et_helice_gauche():
    """Caméra tournée de 90° par rapport aux bobines, hélice gauche : le robot arrive quand même."""
    reg = Regulateur((200.0, 120.0), rotation_camera=90, sens_helice=-1)
    x, y, actif, angle_bobines, f, sens = 40.0, 120.0, False, 0.0, 0.0, 1
    for _ in range(4000):
        for c in reg.commandes(detecter(image(x, y, graine=int(x * 3)))):
            m = c.split()
            if m[0] == "ON": actif = True
            elif m[0] == "OFF": actif = False
            elif m[0] == "SENS": sens = int(m[1])
            elif m[0] == "DIR": angle_bobines = math.radians(float(m[1]))
            elif m[0] == "F": f = float(m[1])
        if not actif and reg.commandes(detecter(image(x, y))) == []:
            if math.hypot(x - 200, y - 120) < reg.rayon + 1: break
        if actif:
            # monde réel : axe image = axe bobines - 90°, hélice gauche avec SENS -1 -> avance selon DIR
            a_img = angle_bobines - math.radians(90)
            v = 0.6 * f * (1 if sens == -1 else -1)
            x += v * math.cos(a_img) * 0.05; y -= v * math.sin(a_img) * 0.05
    assert math.hypot(x - 200, y - 120) < reg.rayon + 1

from pilote_auto import detecter_tous, suivre

def image_essaim(robots, bruit=3.0, graine=0):
    rng = np.random.default_rng(graine)
    img = 200 + rng.normal(0, bruit, (240, 320))
    yy, xx = np.mgrid[0:240, 0:320]
    for x, y, r in robots:
        img[(xx - x) ** 2 + (yy - y) ** 2 < r ** 2] = 40
    return img

def test_detection_de_plusieurs_robots_et_identification_par_taille():
    robots = [(250, 60, 10), (60, 180, 4), (150, 120, 7)]          # grand, petit, moyen
    t = detecter_tous(image_essaim(robots))
    assert len(t) == 3
    petit, moyen, grand = t
    assert math.hypot(petit[0] - 60, petit[1] - 180) < 1.5
    assert math.hypot(moyen[0] - 150, moyen[1] - 120) < 1.5
    assert math.hypot(grand[0] - 250, grand[1] - 60) < 1.5

def test_suivi_conserve_les_identites_quand_les_robots_se_croisent():
    pos = {"A": (100.0, 100.0), "B": (140.0, 100.0)}
    a, b = [100.0, 100.0], [140.0, 100.0]
    for _ in range(20):                       # ils se rapprochent puis se dépassent
        a[0] += 3; b[0] -= 3
        t = detecter_tous(image_essaim([(a[0], a[1] - 15 + 0, 5), (b[0], b[1] + 15, 5)]))
        pos = suivre(pos, t)
        pos = {k: v for k, v in pos.items() if v}
        a_vu, b_vu = pos["A"], pos["B"]
    assert a_vu[0] > b_vu[0], "A et B ont échangé de place sans perdre leur identité"

def test_robot_sorti_du_champ_signale_perdu():
    r = suivre({"A": (10.0, 10.0)}, [(300.0, 200.0, 50)])
    assert r["A"] is None
