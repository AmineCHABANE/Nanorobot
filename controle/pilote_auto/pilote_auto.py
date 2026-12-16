#!/usr/bin/env python3
"""Pilotage automatique en boucle fermée : caméra du microscope -> position du robot -> commandes à l'ESP32.

    python3 pilote_auto.py --port /dev/ttyUSB0 --cible 320 240 --um-par-pixel 1.2
Le robot apparaît sombre sur fond clair (lumière transmise). Il est guidé vers la cible dans le plan
de l'image : DIR <angle> 0 oriente la nage, OFF l'arrête à l'arrivée. Échap pour quitter (OFF envoyé).
Dépendances : numpy ; pour la caméra et le port série : opencv-python, pyserial.
"""
import argparse, math, time
import numpy as np

def detecter(image, seuil=None, aire_min=20):
    """Renvoie (x, y) du centre de la plus grande tache sombre, ou None. image : tableau 2D (niveaux de gris)."""
    img = np.asarray(image, dtype=float)
    if seuil is None:   # fond estimé de façon robuste (médiane), écart minimal de 25 niveaux
        med = np.median(img); mad = np.median(np.abs(img - med)) * 1.4826
        seuil = med - max(6 * mad, 25)
    masque = img < seuil
    if masque.sum() < aire_min:
        return None
    ys, xs = np.nonzero(masque)
    # garder la tache principale : points proches de la médiane (élimine les poussières isolées)
    mx, my = np.median(xs), np.median(ys)
    proche = (np.abs(xs - mx) < 4 * xs.std() + 3) & (np.abs(ys - my) < 4 * ys.std() + 3)
    return float(xs[proche].mean()), float(ys[proche].mean())

def detecter_tous(image, seuil=None, aire_min=20):
    """Toutes les taches sombres : [(x, y, aire)], triées de la plus petite à la plus grande.
    Étiquetage en composantes connexes (8 voisins) sans dépendance autre que numpy."""
    img = np.asarray(image, dtype=float)
    if seuil is None:
        med = np.median(img); mad = np.median(np.abs(img - med)) * 1.4826
        seuil = med - max(6 * mad, 25)
    masque = img < seuil
    vu = np.zeros_like(masque)
    h, w = masque.shape
    taches = []
    for y0, x0 in zip(*np.nonzero(masque)):
        if vu[y0, x0]:
            continue
        pile, xs, ys = [(y0, x0)], [], []
        vu[y0, x0] = True
        while pile:
            y, x = pile.pop(); xs.append(x); ys.append(y)
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    yy, xx = y + dy, x + dx
                    if 0 <= yy < h and 0 <= xx < w and masque[yy, xx] and not vu[yy, xx]:
                        vu[yy, xx] = True; pile.append((yy, xx))
        if len(xs) >= aire_min:
            taches.append((float(np.mean(xs)), float(np.mean(ys)), len(xs)))
    return sorted(taches, key=lambda t: t[2])

def suivre(precedents, taches, saut_max=40.0):
    """Associe chaque robot suivi à la tache la plus proche (identité conservée d'une image à l'autre).
    precedents : {nom: (x, y)}. Renvoie {nom: (x, y) ou None si perdu}."""
    libres = list(taches); res = {}
    for nom, (px, py) in precedents.items():
        if not libres:
            res[nom] = None; continue
        t = min(libres, key=lambda t: math.hypot(t[0] - px, t[1] - py))
        if math.hypot(t[0] - px, t[1] - py) > saut_max:
            res[nom] = None
        else:
            res[nom] = (t[0], t[1]); libres.remove(t)
    return res

class Regulateur:
    """Calcule la commande à envoyer à chaque image."""
    def __init__(self, cible, rayon_arrivee=8.0, f_croisiere=20.0, f_approche=5.0, distance_lente=60.0,
                 rotation_camera=0.0, sens_helice=1):
        """rotation_camera : angle (degrés) de l'axe x de l'image par rapport à l'axe X des bobines.
        sens_helice : 1 pour une hélice droite, -1 si le robot part à l'envers (hélice gauche)."""
        self.cible = cible; self.rayon = rayon_arrivee
        self.rotation = rotation_camera; self.sens = sens_helice
        self.fc, self.fa, self.dl = f_croisiere, f_approche, distance_lente
        self.actif = False; self.derniere = None

    def commandes(self, position):
        if position is None:                               # robot perdu : on coupe par sécurité
            return self._envoyer(["OFF"], "OFF")
        dx, dy = self.cible[0] - position[0], self.cible[1] - position[1]
        dist = math.hypot(dx, dy)
        if dist < self.rayon:
            return self._envoyer(["OFF"], "OFF")
        angle = (math.degrees(math.atan2(-dy, dx)) + self.rotation) % 360   # repère image : y vers le bas
        f = self.fa if dist < self.dl else self.fc
        cmds = [f"DIR {angle:.0f} 0", f"F {f:g}"]
        if not self.actif:
            cmds = [f"SENS {self.sens}"] + cmds + ["ON"]
        return self._envoyer(cmds, "ON")

    def _envoyer(self, cmds, etat):
        if etat == "OFF" and not self.actif:
            return []
        self.actif = etat == "ON"
        return cmds

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--port", required=True); ap.add_argument("--camera", type=int, default=0)
    ap.add_argument("--cible", type=float, nargs=2, required=True, metavar=("X", "Y"))
    ap.add_argument("--champ", type=float, default=5.0)
    ap.add_argument("--rotation-camera", type=float, default=0.0, help="degrés entre l'image et les bobines")
    ap.add_argument("--helice-gauche", action="store_true", help="si le robot part à l'envers")
    ap.add_argument("--eviter", action="store_true", help="contourner les obstacles sombres vus sur la première image")
    ap.add_argument("--rayon-robot", type=float, default=12.0, help="pixels, pour l'évitement")
    a = ap.parse_args()
    import cv2, serial
    ser = serial.Serial(a.port, 115200, timeout=0.1); time.sleep(2)
    ser.write(f"B {a.champ}\n".encode())
    cam = cv2.VideoCapture(a.camera)
    kw = dict(rotation_camera=a.rotation_camera, sens_helice=-1 if a.helice_gauche else 1)
    reg = Regulateur(tuple(a.cible), **kw)
    if a.eviter:                                    # carte des obstacles prise sur la première image
        from chemin import Navigateur, gonfler, obstacles_depuis_image
        ok, img = cam.read()
        gris = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        carte = gonfler(obstacles_depuis_image(gris, detecter(gris), a.rayon_robot), a.rayon_robot * 1.5)
        reg = Navigateur(carte, tuple(a.cible), **kw)
    try:
        while True:
            ok, img = cam.read()
            if not ok: break
            gris = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            pos = detecter(gris)
            for c in reg.commandes(pos):
                ser.write((c + "\n").encode())
            if pos: cv2.circle(img, (int(pos[0]), int(pos[1])), 10, (0, 0, 255), 2)
            cv2.drawMarker(img, (int(a.cible[0]), int(a.cible[1])), (0, 255, 0))
            cv2.imshow("pilote", img)
            if cv2.waitKey(1) == 27: break
    finally:
        ser.write(b"OFF\n"); cam.release()

if __name__ == "__main__":
    main()
