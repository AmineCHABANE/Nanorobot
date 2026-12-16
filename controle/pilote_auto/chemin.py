"""Évitement d'obstacles : chemin calculé autour des obstacles vus à la caméra (v0.8).

1. `obstacles_depuis_image` : pixels sombres de l'image, sauf la tache du robot.
2. `gonfler` : épaissit les obstacles du rayon du robot plus une marge (le robot devient un point).
3. `planifier` : A* sur une grille grossière (8 voisins), puis `simplifier` garde les seuls virages utiles.
4. `Navigateur` : enchaîne les points de passage avec le `Regulateur` du pilote automatique et
   recalcule le chemin si le robot dévie trop.
"""
import heapq, math
import numpy as np
from pilote_auto import Regulateur


def obstacles_depuis_image(image, position_robot=None, rayon_robot=10, seuil=None):
    """Masque booléen des obstacles (sombres sur fond clair), la tache du robot exclue."""
    img = np.asarray(image, dtype=float)
    if seuil is None:
        med = np.median(img); mad = np.median(np.abs(img - med)) * 1.4826
        seuil = med - max(6 * mad, 25)
    masque = img < seuil
    if position_robot is not None:
        yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]]
        masque &= (xx - position_robot[0]) ** 2 + (yy - position_robot[1]) ** 2 > (1.5 * rayon_robot) ** 2
    return masque


def gonfler(masque, rayon):
    """Dilatation par un disque de rayon donné (pixels), sans dépendance autre que numpy."""
    m = np.asarray(masque, dtype=bool)
    r = int(math.ceil(rayon))
    sortie = m.copy()
    h, w = m.shape
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dy * dy > rayon * rayon or (dx == 0 and dy == 0):
                continue
            src = m[max(0, -dy):h - max(0, dy), max(0, -dx):w - max(0, dx)]
            sortie[max(0, dy):h - max(0, -dy), max(0, dx):w - max(0, -dx)] |= src
    return sortie


def _libre_segment(grille, a, b):
    """Vrai si le segment a-b (pixels) ne traverse aucun obstacle."""
    n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]))) + 1
    for k in range(n + 1):
        x = a[0] + (b[0] - a[0]) * k / n; y = a[1] + (b[1] - a[1]) * k / n
        xi, yi = int(round(x)), int(round(y))
        if not (0 <= yi < grille.shape[0] and 0 <= xi < grille.shape[1]) or grille[yi, xi]:
            return False
    return True


def simplifier(chemin, grille):
    """Raccourcit le chemin : on saute tous les points intermédiaires visibles en ligne droite."""
    if len(chemin) < 3:
        return list(chemin)
    res, i = [chemin[0]], 0
    while i < len(chemin) - 1:
        j = len(chemin) - 1
        while j > i + 1 and not _libre_segment(grille, chemin[i], chemin[j]):
            j -= 1
        res.append(chemin[j]); i = j
    return res


def planifier(grille, depart, arrivee, pas=4):
    """A* sur une grille grossière de `pas` pixels. grille : obstacles déjà gonflés.
    Renvoie la liste des points de passage (pixels), départ et arrivée compris, ou None si impossible."""
    g = np.asarray(grille, dtype=bool)
    H, W = g.shape
    hc, wc = (H + pas - 1) // pas, (W + pas - 1) // pas
    occ = np.zeros((hc, wc), dtype=bool)
    for cy in range(hc):
        for cx in range(wc):
            occ[cy, cx] = g[cy * pas:(cy + 1) * pas, cx * pas:(cx + 1) * pas].any()
    cel = lambda p: (min(int(p[1]) // pas, hc - 1), min(int(p[0]) // pas, wc - 1))
    s, t = cel(depart), cel(arrivee)
    if g[int(arrivee[1]), int(arrivee[0])]:
        return None                                   # cible dans un obstacle
    occ[s] = False                                    # le robot peut toujours quitter sa case
    occ[t] = False
    ouverts = [(0.0, s)]; cout = {s: 0.0}; parent = {}
    voisins = [(dy, dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx]
    while ouverts:
        _, c = heapq.heappop(ouverts)
        if c == t:
            break
        for dy, dx in voisins:
            v = (c[0] + dy, c[1] + dx)
            if not (0 <= v[0] < hc and 0 <= v[1] < wc) or occ[v]:
                continue
            if dy and dx and (occ[c[0] + dy, c[1]] or occ[c[0], c[1] + dx]):
                continue                              # pas de coupe en diagonale entre deux obstacles
            nc = cout[c] + math.hypot(dy, dx)
            if nc < cout.get(v, math.inf):
                cout[v] = nc; parent[v] = c
                heapq.heappush(ouverts, (nc + math.hypot(t[0] - v[0], t[1] - v[1]), v))
    if t not in cout:
        return None
    cases = [t]
    while cases[-1] != s:
        cases.append(parent[cases[-1]])
    pts = [tuple(depart)] + [((cx + 0.5) * pas, (cy + 0.5) * pas) for cy, cx in reversed(cases[1:-1])] + [tuple(arrivee)]
    return simplifier(pts, g)


class Navigateur:
    """Suit une liste de points de passage ; recalcule le chemin si le robot s'écarte de plus de `ecart_max`."""
    def __init__(self, grille, cible, rayon_passage=10.0, ecart_max=30.0, pas=4, **regulateur):
        self.grille, self.cible, self.pas = grille, tuple(cible), pas
        self.rayon_passage, self.ecart_max = rayon_passage, ecart_max
        self.reg_kw = regulateur
        self.points = None; self.k = 0; self.reg = None; self.replanifications = 0

    def _segment_distance(self, p):
        a = self.points[self.k - 1] if self.k > 0 else self.points[0]
        b = self.points[self.k]
        ax, ay = a; bx, by = b
        L2 = (bx - ax) ** 2 + (by - ay) ** 2 or 1e-9
        u = max(0.0, min(1.0, ((p[0] - ax) * (bx - ax) + (p[1] - ay) * (by - ay)) / L2))
        return math.hypot(p[0] - ax - u * (bx - ax), p[1] - ay - u * (by - ay))

    def _replanifier(self, position):
        self.points = planifier(self.grille, position, self.cible, self.pas)
        if self.points is None:
            raise RuntimeError("aucun chemin libre jusqu'à la cible")
        self.k = 1; self.replanifications += 1
        self._nouveau_regulateur()

    def _nouveau_regulateur(self):
        dernier = self.k == len(self.points) - 1
        actif = self.reg.actif if self.reg else False
        kw = dict(self.reg_kw)
        if not dernier:
            kw.setdefault("distance_lente", 0.0)      # pleine vitesse jusqu'aux virages
            kw["rayon_arrivee"] = self.rayon_passage
        self.reg = Regulateur(self.points[self.k], **kw)
        self.reg.actif = actif

    def commandes(self, position):
        if position is None:
            return self.reg.commandes(None) if self.reg else []
        if self.points is None or self._segment_distance(position) > self.ecart_max:
            self._replanifier(position)
        while self.k < len(self.points) - 1 and math.hypot(position[0] - self.points[self.k][0],
                                                           position[1] - self.points[self.k][1]) < self.rayon_passage:
            self.k += 1; self._nouveau_regulateur()
        return self.reg.commandes(position)

    @property
    def arrive(self):
        return self.points is not None and self.k == len(self.points) - 1 and self.reg is not None and not self.reg.actif
