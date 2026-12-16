"""Bibliothèque de formes pour microrobots (maillages triangulés, STL binaire).

Les formes se chevauchent au lieu d'être fusionnées : les logiciels d'impression à deux
photons (DeScribe) et les trancheurs résine remplissent correctement des volumes qui se recouvrent.
Unités : celles des paramètres (µm pour les microrobots, mm pour les millirobots).
"""
import math, struct

def _v(a, b): return [b[i] - a[i] for i in range(3)]
def _x(u, v): return [u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0]]
def _n(u):
    m = math.sqrt(sum(c * c for c in u)) or 1.0
    return [c / m for c in u]

def tube(points, rayon, seg=12, ferme=False):
    """Balaye un cercle le long d'une polyligne (liste de points 3D).

    ferme=False : extrémités bouchées. ferme=True : boucle (anneau), le dernier point rejoint le premier.
    Le repère est transporté parallèlement pour éviter les torsions.
    """
    pts = [tuple(p) for p in points]
    n = len(pts)
    def tangente(i):
        if ferme: a, b = pts[(i - 1) % n], pts[(i + 1) % n]
        else: a, b = pts[max(i - 1, 0)], pts[min(i + 1, n - 1)]
        return _n(_v(a, b))
    T0 = tangente(0)
    ref = [0, 0, 1] if abs(T0[2]) < 0.9 else [1, 0, 0]
    N = _n(_x(ref, T0))
    anneaux = []
    for i in range(n):
        T = tangente(i)
        N = _n([N[k] - sum(N[j] * T[j] for j in range(3)) * T[k] for k in range(3)])  # transport parallèle
        B = _x(T, N)
        anneaux.append([tuple(pts[i][k] + rayon * (math.cos(t) * N[k] + math.sin(t) * B[k]) for k in range(3))
                        for t in (2 * math.pi * j / seg for j in range(seg))])
    tris = []
    paires = [(i, i + 1) for i in range(n - 1)] + ([(n - 1, 0)] if ferme else [])
    for i0, i1 in paires:
        r0, r1 = anneaux[i0], anneaux[i1]
        dec = 0
        if ferme and i1 == 0:
            dec = min(range(seg), key=lambda d: sum((r0[0][k] - r1[d][k]) ** 2 for k in range(3)))
        for j in range(seg):
            a, b = r0[j], r0[(j + 1) % seg]
            c, e = r1[(j + 1 + dec) % seg], r1[(j + dec) % seg]
            tris += [(a, b, c), (a, c, e)]
    if not ferme:
        for idx, inv in ((0, True), (n - 1, False)):
            c = pts[idx]
            for j in range(seg):
                a, b = anneaux[idx][j], anneaux[idx][(j + 1) % seg]
                tris.append((c, b, a) if inv else (c, a, b))
    return tris

def cylindre(centre, rayon, hauteur, seg=32):
    cx, cy, cz = centre; tris = []
    for j in range(seg):
        p0, p1 = 2 * math.pi * j / seg, 2 * math.pi * (j + 1) / seg
        a0 = (cx + rayon * math.cos(p0), cy + rayon * math.sin(p0)); a1 = (cx + rayon * math.cos(p1), cy + rayon * math.sin(p1))
        z0, z1 = cz, cz + hauteur
        tris += [((cx, cy, z0), (*a1, z0), (*a0, z0)), ((cx, cy, z1), (*a0, z1), (*a1, z1)),
                 ((*a0, z0), (*a1, z0), (*a1, z1)), ((*a0, z0), (*a1, z1), (*a0, z1))]
    return tris

def boite(mini, maxi):
    x0, y0, z0 = mini; x1, y1, z1 = maxi
    P = [(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
    F = [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    tris = []
    for a, b, c, d in F: tris += [(P[a], P[b], P[c]), (P[a], P[c], P[d])]
    return tris

def cercle(centre, rayon, axe="z", seg=36):
    cx, cy, cz = centre; pts = []
    for j in range(seg):
        t = 2 * math.pi * j / seg; c, s = rayon * math.cos(t), rayon * math.sin(t)
        pts.append({"z": (cx + c, cy + s, cz), "x": (cx, cy + c, cz + s), "y": (cx + c, cy, cz + s)}[axe])
    return pts

def helice_pts(rayon, z0, longueur, tours, seg_tour=32):
    n = max(12, int(tours * seg_tour))
    return [(rayon * math.cos(2 * math.pi * tours * i / n), rayon * math.sin(2 * math.pi * tours * i / n),
             z0 + longueur * i / n) for i in range(n + 1)]

def deplacer(tris, dx=0, dy=0, dz=0):
    return [tuple((p[0] + dx, p[1] + dy, p[2] + dz) for p in t) for t in tris]

def unir(tris):
    """Union booléenne réelle des coques qui se chevauchent (v0.6).

    Sans elle, certains trancheurs remplissent les zones de recouvrement en « pair-impair » et y laissent
    des vides. Nécessite trimesh + manifold3d (pip install -r requirements-tests.txt) ; sinon renvoie
    les triangles tels quels.
    """
    try:
        import numpy as np, trimesh
        import manifold3d  # noqa: F401  (moteur booléen de trimesh)
    except ImportError:
        return tris
    v = np.array(tris, dtype=float).reshape(-1, 3)
    m = trimesh.Trimesh(v, np.arange(len(v)).reshape(-1, 3), process=True)
    coques = m.split(only_watertight=False)
    if len(coques) < 2:
        return tris
    u = trimesh.boolean.union(coques, engine="manifold")
    return [tuple(map(tuple, t)) for t in u.triangles]

def ecrire_stl(chemin, tris, titre="microrobot", union=False):
    if union:
        tris = unir(tris)
    with open(chemin, "wb") as f:
        f.write(titre.encode("ascii", "replace")[:80].ljust(80, b" "))
        f.write(struct.pack("<I", len(tris)))
        for a, b, c in tris:
            f.write(struct.pack("<3f", *_n(_x(_v(a, b), _v(a, c)))))
            for p in (a, b, c): f.write(struct.pack("<3f", *p))
            f.write(b"\0\0")

# ---------------------------------------------------------------- architectures
def nageur(L, D, d, tours, tete_d, tete_h):
    """Hélice sur disque d'ancrage (référence : Hélice v1)."""
    z0 = tete_h + d / 2 - min(1.0, d / 4)
    R = (D - d) / 2
    pts = helice_pts(R, z0, L - tete_h - d, tours)
    bas = [(0, 0, z0), pts[0]]                      # relie l'hélice au disque d'ancrage
    haut = [pts[-1], (0, 0, pts[-1][2])]            # ramène le sommet sur l'axe (fixe cage, fourche)
    # « soudures » sphériques : garantissent un vrai recouvrement de volume à chaque jonction,
    # quel que soit le nombre de tours (entier ou non)
    soudures = []
    for c in (pts[0], pts[-1], (0, 0, pts[-1][2]), (0, 0, z0)):
        soudures += sphere(c, d * 0.55, seg=12, anneaux=6)
    return (cylindre((0, 0, 0), tete_d / 2, tete_h) + tube(bas, d / 2, seg=12)
            + tube(pts, d / 2) + tube(haut, d / 2, seg=12) + soudures)

def nageur_cage(L, D, d, tours, tete_d, tete_h, cage_d, barreau):
    """Hélice + cage sphérique ajourée au sommet pour transporter une charge (cellule, bille, gel)."""
    tris = nageur(L, D, d, tours, tete_d, tete_h)
    zc = L + cage_d / 2 - barreau
    r = cage_d / 2
    for k in range(4):                      # 4 méridiens
        ang = math.pi * k / 4
        pts = [(r * math.cos(t) * math.cos(ang), r * math.cos(t) * math.sin(ang), zc + r * math.sin(t))
               for t in (2 * math.pi * j / 36 for j in range(36))]
        tris += tube(pts, barreau / 2, seg=8, ferme=True)
    tris += tube(cercle((0, 0, zc), r), barreau / 2, seg=8, ferme=True)   # équateur
    tris += tube([(0, 0, L - d), (0, 0, zc - r + barreau / 2)], barreau / 2, seg=8)  # mât
    return tris

def nageur_fourche(L, D, d, tours, tete_d, tete_h, ecart, dent_l, dent_d):
    """Hélice + fourche à deux dents à l'avant pour pousser ou saisir une pièce."""
    tris = nageur(L, D, d, tours, tete_d, tete_h)
    zt = L - d / 2
    tris += tube([(-ecart / 2 - dent_d, 0, zt), (ecart / 2 + dent_d, 0, zt)], dent_d / 2, seg=8)  # traverse
    tris += tube([(0, 0, L - d * 1.5), (0, 0, zt)], dent_d / 2, seg=8)
    for s in (-1, 1):
        x = s * (ecart / 2 + dent_d / 2)
        tris += tube([(x, 0, zt), (x, 0, zt + dent_l)], dent_d / 2, seg=8)
    return tris

def culbuteur(L, l, e, picots=0, picot_h=0.0, picot_d=0.0):
    """Plaque rectangulaire qui roule bout sur bout sous champ tournant (« microtumbler »)."""
    tris = boite((-L / 2, -l / 2, 0), (L / 2, l / 2, e))
    picots = int(round(picots))
    for i in range(picots):
        x = -L / 2 + L * (i + 0.5) / picots
        for y in (-l / 4, l / 4):
            tris += cylindre((x, y, e - 0.1 * picot_h), picot_d / 2, picot_h * 1.1, seg=10)
    return tris

def rouleau_brosse(L, D, poils, poil_l, poil_d):
    """Cylindre couché (axe x) hérissé de poils radiaux : roule et brosse une surface."""
    poils = max(3, int(round(poils)))
    tris = tube([(-L / 2, 0, D / 2 + poil_l), (L / 2, 0, D / 2 + poil_l)], D / 2, seg=24)
    rangs = max(2, int(L / (poil_d * 4)))
    for i in range(rangs):
        x = -L / 2 + L * (i + 0.5) / rangs
        for k in range(poils):
            t = 2 * math.pi * (k + 0.5 * (i % 2)) / poils
            c = (x, 0, D / 2 + poil_l)
            a = (x, (D / 2 - poil_d) * math.cos(t), c[2] + (D / 2 - poil_d) * math.sin(t))
            b = (x, (D / 2 + poil_l) * math.cos(t), c[2] + (D / 2 + poil_l) * math.sin(t))
            tris += tube([a, b], poil_d / 2, seg=6)
    return tris

def millirobot(L, D, d, tours, aimant_d, aimant_h):
    """Version millimétrique imprimable en résine de bureau : hélice + godet pour aimant NdFeB."""
    socle_h = 1.0
    tris = cylindre((0, 0, 0), aimant_d / 2 + 0.8, socle_h)
    tris += tube(cercle((0, 0, socle_h + aimant_h * 0.35), aimant_d / 2 + 0.4 + 0.15), 0.4, seg=10, ferme=True)
    tris += tube(cercle((0, 0, socle_h + aimant_h * 0.75), aimant_d / 2 + 0.4 + 0.15), 0.4, seg=10, ferme=True)
    for k in range(4):   # 4 montants du godet
        t = math.pi / 2 * k; r = aimant_d / 2 + 0.55
        tris += tube([(r * math.cos(t), r * math.sin(t), socle_h * 0.5), (r * math.cos(t), r * math.sin(t), socle_h + aimant_h * 0.9)], 0.35, seg=8)
    pts = helice_pts((D - d) / 2, 0, L, tours)
    tris += deplacer(tube(pts, d / 2), dz=-L + 0.3)                      # hélice sous le socle
    haut = (pts[-1][0], pts[-1][1], 0.3)                                   # sommet de l'hélice
    centre = (0, 0, 0.3)
    tris += tube([haut, centre], d / 2, seg=10)                             # rayon vers l'axe
    tris += tube([centre, (0, 0, socle_h * 0.8)], d / 2, seg=10)            # pilier dans le socle
    tris += sphere(haut, d * 0.55, seg=12, anneaux=6) + sphere(centre, d * 0.55, seg=12, anneaux=6)
    return deplacer(tris, dz=L)

# ---------------------------------------------------------------- primitives supplémentaires
def sphere(centre, rayon, seg=24, anneaux=12):
    cx, cy, cz = centre; P = []
    for i in range(anneaux + 1):
        t = math.pi * i / anneaux
        P.append([(cx + rayon * math.sin(t) * math.cos(2 * math.pi * j / seg),
                   cy + rayon * math.sin(t) * math.sin(2 * math.pi * j / seg), cz + rayon * math.cos(t)) for j in range(seg)])
    tris = []
    for i in range(anneaux):
        for j in range(seg):
            a, b = P[i][j], P[i][(j + 1) % seg]; c, d = P[i + 1][(j + 1) % seg], P[i + 1][j]
            if i > 0: tris.append((a, d, b))
            if i < anneaux - 1: tris.append((b, d, c))
    return tris

def cone(base, rayon, hauteur, seg=24):
    """Cône plein, base dans le plan z = base[2], pointe vers +z."""
    cx, cy, cz = base; sommet = (cx, cy, cz + hauteur); tris = []
    for j in range(seg):
        p0, p1 = 2 * math.pi * j / seg, 2 * math.pi * (j + 1) / seg
        a = (cx + rayon * math.cos(p0), cy + rayon * math.sin(p0), cz); b = (cx + rayon * math.cos(p1), cy + rayon * math.sin(p1), cz)
        tris += [((cx, cy, cz), b, a), (a, b, sommet)]
    return tris

def prisme(points_bas, hauteur_vec):
    """Prisme convexe : polygone (sens trigonométrique vu de dessus) extrudé selon hauteur_vec."""
    n = len(points_bas); haut = [tuple(p[k] + hauteur_vec[k] for k in range(3)) for p in points_bas]
    tris = []
    for i in range(1, n - 1):
        tris += [(points_bas[0], points_bas[i + 1], points_bas[i]), (haut[0], haut[i], haut[i + 1])]
    for i in range(n):
        a, b = points_bas[i], points_bas[(i + 1) % n]; c, d = haut[(i + 1) % n], haut[i]
        tris += [(a, b, c), (a, c, d)]
    return tris

# ---------------------------------------------------------------- nouvelles architectures (v0.3)
def foreuse(L, D, d, tours, tete_d, tete_h, pointe_l):
    """Nageur-foreuse : hélice + pointe conique pour pénétrer un gel ou un biofilm (tire-bouchon)."""
    tris = nageur(L, D, d, tours, tete_d, tete_h)
    return tris + cone((0, 0, L - d), d * 1.2, pointe_l + d)

def pelleteuse(L, l, e, pelle_l, angle_deg):
    """Culbuteur avec une pelle inclinée à l'avant : pousse et rassemble des particules."""
    tris = boite((-L / 2, -l / 2, 0), (L / 2, l / 2, e))
    a = math.radians(angle_deg); ep = e * 0.5
    x0 = L / 2 - ep
    base = [(x0, -l / 2, 0), (x0 + ep, -l / 2, 0), (x0 + ep + pelle_l * math.cos(a), -l / 2, pelle_l * math.sin(a)),
            (x0 + pelle_l * math.cos(a), -l / 2, pelle_l * math.sin(a))]
    base = [base[0], base[1], base[2], base[3]]
    return tris + prisme(base[::-1], (0, l, 0))

def agitateur(L, d, socle_h):
    """Barreau agitateur : bâtonnet aimanté qui tourne sur place au fond d'un micro-puits."""
    z = socle_h + d / 2
    return tube([(-L / 2, 0, z), (L / 2, 0, z)], d / 2, seg=16) + cylindre((0, 0, 0), d * 0.6, socle_h + d / 2, seg=16)

def sphere_roulante(D, pied_d, pied_h):
    """Sphère à demi-couche magnétique (Janus) qui roule sur une surface ; pied détachable pour l'impression."""
    return sphere((0, 0, pied_h + D / 2), D / 2) + cylindre((0, 0, 0), pied_d / 2, pied_h + D * 0.1, seg=12)

def culbuteur_milli(L, l, e, aimant_d, aimant_h):
    """Culbuteur millimétrique pour le kit : plaque + godet d'aimant au centre (résine de bureau)."""
    tris = boite((-L / 2, -l / 2, 0), (L / 2, l / 2, e))
    r = aimant_d / 2 + 0.55
    for k in range(4):
        t = math.pi / 2 * k + math.pi / 4
        tris += tube([(r * math.cos(t), r * math.sin(t), e * 0.5), (r * math.cos(t), r * math.sin(t), e + aimant_h * 0.9)], 0.35, seg=8)
    tris += tube(cercle((0, 0, e + aimant_h * 0.6), r), 0.35, seg=8, ferme=True)
    return tris

def duo(L1, D1, d1, L2, D2, d2, ecart):
    """Deux nageurs de tailles différentes sur un même substrat : ils décrochent à des fréquences différentes,
    ce qui permet de piloter l'un sans l'autre avec un seul champ (adressage sélectif)."""
    a = nageur(L1, D1, d1, 3, D1 * 0.7, d1)
    b = nageur(L2, D2, d2, 4, D2 * 0.7, d2)
    return a + deplacer(b, dx=ecart)

def groupe(ecart, *robots):
    """Plusieurs nageurs (6 paramètres chacun) alignés sur x, espacés de `ecart` entre bords."""
    tris, x = [], 0.0
    for k in range(0, len(robots), 6):
        L, D, d, tours, td, th = robots[k:k + 6]
        x += max(D, td) / 2
        tris += deplacer(nageur(L, D, d, tours, td, th), dx=x)
        x += max(D, td) / 2 + ecart
    return tris

# ---------------------------------------------------------------- v0.6
def godet_bille(x, y, z0, bille_d, montant=0.35):
    """Godet pour bille NdFeB libre de tourner : 4 montants + anneau supérieur (bille posée sur z0).
    La bille se place à la main puis une goutte de résine polymérisée aux UV ferme le haut."""
    rp = 0.525 * bille_d + montant           # montants hors de la bille (jeu de 5 %)
    h = z0 + bille_d * 0.9
    tris = []
    for k in range(4):
        t = math.pi / 2 * k + math.pi / 4
        tris += tube([(x + rp * math.cos(t), y + rp * math.sin(t), z0 - montant), (x + rp * math.cos(t), y + rp * math.sin(t), h)],
                     montant, seg=8)
    tris += tube(cercle((x, y, h), rp), montant, seg=8, ferme=True)
    return tris

def cube_modulaire(cote, paroi, bille_d):
    """Cube creux contenant une bille NdFeB libre : les cubes s'orientent et s'assemblent tout seuls
    (face contre face), et roulent sous un champ tournant. Trou carré sur le dessus pour placer la bille
    puis le reboucher d'une goutte de résine ; il sert aussi à vider la résine non polymérisée."""
    c, w = cote, paroi
    trou = bille_d * 1.1
    e = min(0.02, w / 10)                           # petits décalages : aucun sommet commun entre parois
    tris = boite((0, 0, 0), (c, c, w))
    tris += boite((0, e, e), (w, c - e, c - e)) + boite((c - w, e, e), (c, c - e, c - e))
    tris += boite((2 * e, 0, e), (c - 2 * e, w, c - e)) + boite((2 * e, c - w, e), (c - 2 * e, c, c - e))
    a, b = (c - trou) / 2, (c + trou) / 2         # dessus : cadre autour du trou
    tris += boite((0, 0, c - w), (a, c, c)) + boite((b, 0, c - w), (c, c, c))
    tris += boite((a - 0.01, 0, c - w), (b + 0.01, a, c)) + boite((a - 0.01, b, c - w), (b + 0.01, c, c))
    return deplacer(tris, -c / 2, -c / 2, 0)

def pince(L_bras, l, e, charniere_e, bille_d, ecart):
    """Pince à deux billes aimantées (principe Purdue 2026). Chaque bras porte une bille NdFeB libre.
    Champ selon y (axe des billes) : les billes s'alignent bout à bout et s'attirent, la pince serre.
    Champ selon x : elles se retrouvent côte à côte et se repoussent, la pince s'ouvre.
    Les bras sont reliés au talon par des charnières souples (résine flexible conseillée)."""
    h = 3 * charniere_e                              # longueur de charnière
    yb = ecart / 2 + l / 2                           # axe de chaque bras
    tris = boite((0, -yb - l / 2, 0), (l, yb + l / 2, e))          # talon
    x0, x1 = l + h, l + h + L_bras
    for s in (-1, 1):
        y = s * yb
        tris += boite((l - 0.1, y - charniere_e / 2, 0), (x0 + 0.1, y + charniere_e / 2, e))   # charnière
        tris += boite((x0, y - l / 2, 0), (x1, y + l / 2, e))                                  # bras
        mors_in = s * 0.15                            # 0,3 mm entre les mors au repos
        ya, yc = sorted((y - s * l / 2 + s * 0.1, mors_in))
        tris += boite((x1 - l, ya, 0), (x1, yc, e))                                            # mors
        tris += godet_bille(x0 + L_bras * 0.45, y, e, bille_d)
    return tris
