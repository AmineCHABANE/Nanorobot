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
