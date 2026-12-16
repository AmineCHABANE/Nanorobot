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
    """Balaye un cercle le long d'une polyligne (liste de points 3D). Extrémités bouchées sauf si ferme."""
    pts = list(points)
    if ferme: pts = pts + [pts[0], pts[1]]
    anneaux = []
    ref_prec = None
    for i, p in enumerate(pts if not ferme else pts[:-1]):
        a = pts[max(i - 1, 0)]; b = pts[min(i + 1, len(pts) - 1)]
        T = _n(_v(a, b))
        ref = ref_prec or ([0, 0, 1] if abs(T[2]) < 0.9 else [1, 0, 0])
        N = _n(_x(ref, T)) if ref_prec is None else _n(_x(T, _x(ref_prec, T)))
        if ref_prec is not None:
            N = _n([ref_prec[k] - sum(ref_prec[j]*T[j] for j in range(3)) * T[k] for k in range(3)])
        B = _x(T, N); ref_prec = N
        anneaux.append([tuple(p[k] + rayon * (math.cos(t) * N[k] + math.sin(t) * B[k]) for k in range(3))
                        for t in (2 * math.pi * j / seg for j in range(seg))])
    tris = []
    for i in range(len(anneaux) - 1):
        r0, r1 = anneaux[i], anneaux[i + 1]
        for j in range(seg):
            a, b, c, e = r0[j], r0[(j + 1) % seg], r1[(j + 1) % seg], r1[j]
            tris += [(a, b, c), (a, c, e)]
    if not ferme:
        for idx, inv in ((0, True), (len(anneaux) - 1, False)):
            c = tuple(pts[idx])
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

def ecrire_stl(chemin, tris, titre="microrobot"):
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
    rayon_ancrage = [(0, 0, z0), (R, 0, z0)]            # relie solidement l'hélice au disque
    return (cylindre((0, 0, 0), tete_d / 2, tete_h) + tube(rayon_ancrage, d / 2, seg=12)
            + tube(helice_pts(R, z0, L - tete_h - d, tours), d / 2))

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
    for i in range(picots):
        x = -L / 2 + L * (i + 0.5) / picots
        for y in (-l / 4, l / 4):
            tris += cylindre((x, y, e - 0.1 * picot_h), picot_d / 2, picot_h * 1.1, seg=10)
    return tris

def rouleau_brosse(L, D, poils, poil_l, poil_d):
    """Cylindre couché (axe x) hérissé de poils radiaux : roule et brosse une surface."""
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
    tris += deplacer(tube(helice_pts((D - d) / 2, 0, L, tours), d / 2), dz=-L + 0.3)  # hélice sous le socle
    return deplacer(tris, dz=L)
