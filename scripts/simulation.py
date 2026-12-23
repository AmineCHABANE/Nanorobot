"""Simulation physique simplifiée des robots (bas nombre de Reynolds).

Modèles :
- nageurs hélicoïdaux : théorie des forces résistives (Gray et Hancock) + couple magnétique,
  intégration temporelle de l'angle du robot qui suit (ou décroche de) un champ tournant ;
- culbuteurs et rouleaux : roulement sans glissement idéalisé, couple magnétique contre poids ;
- millirobots : aimant NdFeB, vérification du nombre de Reynolds dans le liquide choisi.
Ordres de grandeur : à recaler sur les premières mesures (paramètre efficacite_moment).

Rendement du moment magnétique (part de l'aimantation à saturation réellement utile) : il dépend
de la forme du dépôt, d'où trois constantes documentées, utilisées partout (v0.6) :
- EFFICACITE_HELICE = 0.05 : le film suit le fil hélicoïdal (anisotropie de forme), son moment
  perpendiculaire à l'axe se compense presque d'un tour à l'autre ; 5 % est une hypothèse prudente
  tirée des nageurs nickelés publiés, à recaler avec scripts/recalage.py ;
- EFFICACITE_PLAQUE = 0.5 : film plan aimanté dans son plan (facteur démagnétisant ≈ épaisseur/longueur,
  quelques 1e-4), saturé dès 1 mT en théorie ; 50 % couvre les défauts de dépôt et l'aimantation incomplète ;
- EFFICACITE_BATONNET = 0.3 : bâtonnet nickelé (agitateur) aimanté selon sa longueur, entre les deux.
"""
import math
from dataclasses import dataclass

G = 9.81
MS_NI = 4.85e5          # A/m
MATERIAUX = {          # aimantation à saturation (A/m) des revêtements magnétiques
    "Ni": 4.85e5,      # stable, toxique sans couche de titane
    "Fe": 1.71e6,      # biodégradable par corrosion, 3,5 fois plus aimanté
    "Co": 1.40e6,      # très aimanté, toxique
}
BR_NDFEB = 1.3          # T, aimantation rémanente d'un aimant N42
MU0 = 4e-7 * math.pi
RHO_RESINE = 1200.0     # kg/m³, IP-S polymérisée (approximation)
RHO_NI = 8900.0
EFFICACITE_HELICE = 0.05
EFFICACITE_PLAQUE = 0.5
EFFICACITE_BATONNET = 0.3

@dataclass
class Liquide:
    nom: str
    viscosite: float      # Pa.s
    densite: float        # kg/m³

EAU = Liquide("eau", 1.0e-3, 1000.0)
GLYCERINE = Liquide("glycérine", 1.0, 1260.0)
SIROP = Liquide("sirop de glucose", 10.0, 1400.0)

@dataclass
class ModeleHelice:
    A: float       # N.s/m : traînée axiale (hélice + tête)
    B: float       # N.s   : couplage rotation -> poussée
    D: float       # N.m.s : traînée en rotation effective
    m: float       # A.m²  : moment magnétique perpendiculaire à l'axe
    volume: float  # m³
    longueur: float  # m
    volume_metal: float = 0.0  # m³ de revêtement magnétique (compte dans le poids)

def modele_helice(L, D, d, tours, tete_d, tete_h, liquide=EAU, ep_ni_nm=150.0, efficacite_moment=EFFICACITE_HELICE,
                  unite=1e-6, aimant=None, charge_d=0.0, materiau="Ni"):
    """charge_d : diamètre d'une charge ou d'un outil porté en bout d'axe (cage, fourche), traité comme une sphère."""
    if not (L > 0 and D > d > 0 and tours > 0 and tete_d >= 0 and tete_h >= 0 and L - tete_h - d > 0):
        raise ValueError(f"géométrie d'hélice impossible : L={L} D={D} d={d} tours={tours} tête=({tete_d},{tete_h})")
    if materiau not in MATERIAUX:
        raise ValueError(f"matériau inconnu : {materiau}")
    mu = liquide.viscosite
    R = (D - d) / 2 * unite; a = d / 2 * unite
    lam = (L - tete_h - d) / tours * unite
    Lf = tours * math.hypot(2 * math.pi * R, lam)
    psi = math.atan2(2 * math.pi * R, lam); s, c = math.sin(psi), math.cos(psi)
    lg = math.log(2 * lam / a)
    xt = 2 * math.pi * mu / (lg - 0.5); xn = 4 * math.pi * mu / (lg + 0.5)
    A = Lf * (xt * c * c + xn * s * s)
    B = Lf * (xn - xt) * s * c * R
    Dr = Lf * R * R * (xt * s * s + xn * c * c)
    rt = (tete_d * tete_h * 0.75) ** 0.5 / 2 * unite
    At, Dt = 6 * math.pi * mu * rt, 8 * math.pi * mu * rt ** 3
    if charge_d:
        rc = charge_d / 2 * unite
        At += 6 * math.pi * mu * rc
        Dt += 8 * math.pi * mu * rc ** 3
    vol = Lf * math.pi * a * a + math.pi * (tete_d / 2 * unite) ** 2 * tete_h * unite
    v_metal = 0.0
    if aimant:                                    # (diamètre, hauteur) dans la même unité
        ad, ah = aimant[0] * unite, aimant[1] * unite
        va = math.pi * (ad / 2) ** 2 * ah
        m = BR_NDFEB / MU0 * va
        v_metal = va
        At += 6 * math.pi * mu * (va * 3 / (4 * math.pi)) ** (1 / 3)
        Dt += 8 * math.pi * mu * (va * 3 / (4 * math.pi))
    else:
        v_metal = Lf * math.pi * a * ep_ni_nm * 1e-9     # demi-surface métallisée (dépôt directionnel)
        m = MATERIAUX[materiau] * v_metal * efficacite_moment
    return ModeleHelice(A + At, B, Dr + Dt - B * B / (A + At), m, vol, L * unite, v_metal)

# Hélice en ruban effilé (RUB) : plaque vrillée, plus large au centre (w_max) qu'aux bouts (w_min).
# Recalage sur la seule mesure publiée (Kahn et al., arXiv 2509.07959 : ruban de 10 mm, 6,5 mm de large,
# vrillé d'un tour, glycérine 1,14 Pa·s, aimant NdFeB) : 2,1 mm/s à 5 Hz, soit 0,42 mm par tour, quand
# la théorie des forces résistives locales sur plaque (ci-dessous) en donne 1,1 : facteur 0,38.
EFFICACITE_RUBAN = 0.38


def modele_ruban(L, w_max, w_min, ep, pas, liquide=GLYCERINE, unite=1e-3, aimant=(2, 1), nz=120, nr=24):
    """Plaque vrillée (pas = longueur d'un tour de vrille), largeur linéaire du centre (w_max) aux bouts (w_min).
    Chaque élément de surface reçoit une traînée de plaque : normale 16 µ / (π w/2) par unité d'aire,
    tangentielle 1,5 fois plus faible (rapport disque de face / disque par la tranche)."""
    if not (L > 0 and w_max > w_min > 0 and ep > 0 and pas > 0):
        raise ValueError(f"ruban impossible : L={L} w={w_max}->{w_min} ep={ep} pas={pas}")
    mu = liquide.viscosite
    L_, wM, wm, lam = L * unite, w_max * unite, w_min * unite, pas * unite
    A = B = Dr = 0.0
    dz = L_ / nz
    for i in range(nz):
        z = (i + 0.5) * dz - L_ / 2
        w = wM - (wM - wm) * abs(z) / (L_ / 2)
        phi = 2 * math.pi * z / lam
        cn = 16 * mu / (math.pi * w / 2); ct = cn / 1.5
        c, s_ = math.cos(phi), math.sin(phi)
        dr = w / nr
        for j in range(nr):
            r = -w / 2 + (j + 0.5) * dr
            # normale de l'hélicoïde : e_r x (d/dphi) = (cos, sin, 0) x (-r sin, r cos, lam/2pi)
            k = lam / (2 * math.pi)
            n = (s_ * k, -c * k, r)
            nn = math.sqrt(n[0] ** 2 + n[1] ** 2 + n[2] ** 2)
            n = (n[0] / nn, n[1] / nn, n[2] / nn)
            da = dr * dz
            # translation axiale U = 1
            un = n[2]
            A += (cn * un * n[2] + ct * (1 - un * n[2])) * da
            # rotation w = 1 autour de z : vitesse (-r sin, r cos, 0)
            v = (-r * s_, r * c, 0.0)
            vn = v[0] * n[0] + v[1] * n[1]
            fz = -(cn * vn * n[2] + ct * (0.0 - vn * n[2])) * da
            B += fz
            fx = -(cn * vn * n[0] + ct * (v[0] - vn * n[0])) * da
            fy = -(cn * vn * n[1] + ct * (v[1] - vn * n[1])) * da
            Dr += -((r * c) * fy - (r * s_) * fx)
    ad, ah = aimant[0] * unite, aimant[1] * unite
    va = math.pi * (ad / 2) ** 2 * ah
    m = BR_NDFEB / MU0 * va
    ra = (va * 3 / (4 * math.pi)) ** (1 / 3)
    A += 6 * math.pi * mu * ra; Dr += 8 * math.pi * mu * ra ** 3
    B *= EFFICACITE_RUBAN
    vol = (wM + wm) / 2 * L_ * ep * unite
    return ModeleHelice(A, B, Dr - B * B / A, m, vol + va, L_, va)


def frequence_decrochage(mod: ModeleHelice, champ_T):
    return mod.m * champ_T / (2 * math.pi * mod.D)

def nager(mod: ModeleHelice, champ_T, f_hz, duree=None, pas=None):
    """Intègre dphi/dt = (m B / D) sin(theta_champ - phi). Renvoie la vitesse moyenne (m/s)."""
    if champ_T == 0 or f_hz == 0 or mod.m == 0:
        return 0.0
    if not (mod.D > 0 and mod.A > 0) or not all(math.isfinite(v) for v in (champ_T, f_hz, mod.m)):
        raise ValueError("modèle ou commande non physique (traînée <= 0 ou valeur non finie)")
    w = 2 * math.pi * f_hz
    k = mod.m * champ_T / mod.D
    periode = 1 / abs(f_hz)
    duree = duree or 40 * periode
    pas = pas or min(periode / 400, 0.05 / abs(k))   # abs : un champ négatif ne doit pas bloquer la boucle
    pas = max(pas, duree / 2_000_000)                 # au plus 2 millions de pas
    t = phi = x = 0.0
    while t < duree:
        dphi = k * math.sin(w * t - phi)
        phi += dphi * pas
        x += mod.B / mod.A * dphi * pas
        t += pas
    return x / duree

def vitesse_sedimentation(mod: ModeleHelice, liquide=EAU, densite=RHO_RESINE, densite_metal=RHO_NI):
    """Vitesse de chute (m/s), revêtement magnétique compris (v0.6 : le nickel était oublié)."""
    poids = (densite - liquide.densite) * mod.volume + (densite_metal - liquide.densite) * mod.volume_metal
    return poids * G / mod.A

def reynolds(vitesse, longueur, liquide):
    return liquide.densite * abs(vitesse) * longueur / liquide.viscosite

def couple_culbuteur(L, l, e, champ_T, ep_ni_nm=150.0, efficacite_moment=EFFICACITE_PLAQUE, liquide=EAU, unite=1e-6):
    """Rapport couple magnétique / couple de basculement dû au poids (doit être > 1)."""
    L, l, e = L * unite, l * unite, e * unite
    v_ni = L * l * ep_ni_nm * 1e-9
    m = MS_NI * v_ni * efficacite_moment
    poids = ((RHO_RESINE - liquide.densite) * L * l * e + (RHO_NI - liquide.densite) * v_ni) * G
    return m * champ_T / (poids * L / 2)

def vitesse_roulement(perimetre_m, f_hz, glissement=0.5):
    return perimetre_m * f_hz * (1 - glissement)


def decrochage_agitateur(L, d, champ_T, ep_ni_nm=150.0, efficacite_moment=EFFICACITE_BATONNET, liquide=EAU, unite=1e-6):
    """Fréquence de décrochage d'un bâtonnet qui tourne sur place (théorie des corps élancés)."""
    L, d = L * unite, d * unite
    xn = 4 * math.pi * liquide.viscosite / (math.log(L / d) + 0.5)
    traine = xn * L ** 3 / 12
    m = MS_NI * L * math.pi * d / 2 * ep_ni_nm * 1e-9 * efficacite_moment
    return m * champ_T / (2 * math.pi * traine)

def adressage_selectif(p, champ_T=0.002):
    """Duo de nageurs : fréquence où le petit nage et le grand décroche. Renvoie les deux vitesses."""
    L1, D1, d1, L2, D2, d2, _ = p
    petit = modele_helice(L1, D1, d1, 3, D1 * 0.7, d1)
    grand = modele_helice(L2, D2, d2, 4, D2 * 0.7, d2)
    fp, fg = frequence_decrochage(petit, champ_T), frequence_decrochage(grand, champ_T)
    f = min(0.85 * fp, 60.0)
    # sélectif seulement si le petit tient encore quand le grand a décroché (marge de 20 %)
    return dict(champ_T=champ_T, fd_petit=fp, fd_grand=fg, f_selective=f, selectif_possible=f > 1.2 * fg,
                v_petit=nager(petit, champ_T, f), v_grand=nager(grand, champ_T, f),
                f_commune=0.7 * min(fp, fg),
                v_petit_commun=nager(petit, champ_T, 0.7 * min(fp, fg)), v_grand_commun=nager(grand, champ_T, 0.7 * min(fp, fg)))


# ---------------------------------------------------------------- adressage sélectif de N robots (v0.4)
def matrice_vitesses(modeles, champ_T, frequences, duree=None):
    """V[i][j] = vitesse moyenne du robot i à la fréquence j (m/s). Un seul champ commun à tous."""
    return [[nager(m, champ_T, f, duree) for f in frequences] for m in modeles]

def frequences_de_commande(modeles, champ_T, f_max=60.0):
    """Une fréquence par « bande » : sous le décrochage du plus lent, puis entre deux décrochages successifs."""
    fd = sorted(frequence_decrochage(m, champ_T) for m in modeles)
    if fd[-1] > f_max:
        raise ValueError("le robot le plus rapide décroche au-delà de la fréquence max du pilote")
    bornes = [0.0] + fd
    return [0.7 * fd[0]] + [math.sqrt(bornes[k] * bornes[k + 1]) * 1.05 for k in range(1, len(fd))]

def _resoudre(V, d):
    """Élimination de Gauss avec pivot partiel (pas de dépendance externe)."""
    n = len(d); M = [row[:] + [d[i]] for i, row in enumerate(V)]
    echelle = max((abs(v) for row in V for v in row), default=0.0)
    if echelle == 0: raise ValueError("matrice de vitesses nulle")
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M[r][c]))
        # seuil relatif : un pivot mille fois plus petit que les vitesses = robots quasi indiscernables
        if abs(M[p][c]) < 1e-3 * echelle: raise ValueError("matrice de vitesses mal conditionnée : robots non séparables")
        M[c], M[p] = M[p], M[c]
        for r in range(n):
            if r != c:
                k = M[r][c] / M[c][c]
                M[r] = [M[r][j] - k * M[c][j] for j in range(n + 1)]
    return [M[i][n] / M[i][i] for i in range(n)]

def planifier(modeles, champ_T, deplacements, f_max=60.0):
    """Durées (s) à passer à chaque fréquence pour que le robot i parcoure deplacements[i] (m) le long de l'axe commun.
    Une durée négative = même fréquence avec le sens de rotation inversé (REV). Renvoie [(f, durée), ...]."""
    fs = frequences_de_commande(modeles, champ_T, f_max)
    V = matrice_vitesses(modeles, champ_T, fs)
    return list(zip(fs, _resoudre(V, deplacements))), V

def executer(modeles, champ_T, plan):
    """Simule l'exécution d'un plan et renvoie le déplacement de chaque robot (m)."""
    return [sum(math.copysign(1, t) * nager(m, champ_T, f) * abs(t) for f, t in plan) for m in modeles]


def planifier_2d(modeles, champ_T, cibles_xy, f_max=60.0):
    """Cibles en 2D : un plan le long de x (DIR 0) puis un plan le long de y (DIR 90).
    Renvoie [(lacet_deg, f, durée), ...]."""
    px, _ = planifier(modeles, champ_T, [c[0] for c in cibles_xy], f_max)
    py, _ = planifier(modeles, champ_T, [c[1] for c in cibles_xy], f_max)
    return [(0.0, f, t) for f, t in px] + [(90.0, f, t) for f, t in py]

def executer_2d(modeles, champ_T, plan):
    pos = [[0.0, 0.0] for _ in modeles]
    for lacet, f, t in plan:
        axe = 0 if lacet == 0 else 1
        for i, m in enumerate(modeles):
            pos[i][axe] += math.copysign(1, t) * nager(m, champ_T, f) * abs(t)
    return pos


# ---------------------------------------------------------------- v0.6 : billes NdFeB libres (CUB, PIN)
RHO_NDFEB = 7500.0
E_RESINE_STANDARD = 2.0e9    # Pa, résine de bureau standard (ordre de grandeur)
E_RESINE_FLEXIBLE = 8.0e6    # Pa, résine flexible type 80A (ordre de grandeur, à vérifier sur la fiche)

def moment_bille(bille_d_m):
    """Moment (A.m²) d'une bille NdFeB N42 de diamètre donné (m)."""
    return BR_NDFEB / MU0 * math.pi * bille_d_m ** 3 / 6

def force_dipoles(m, r, alignes=True):
    """Force entre deux dipôles identiques distants de r : bout à bout (attraction) ou côte à côte (répulsion)."""
    return (3 if alignes else 1.5) * MU0 * m * m / (2 * math.pi * r ** 4)

def champ_voisin(m, r):
    """Champ (T) créé par un dipôle sur son axe à la distance r : il doit rester petit devant le champ des bobines."""
    return MU0 * m / (2 * math.pi * r ** 3)

def cube_modulaire(cote, paroi, bille_d, liquide=None, unite=1e-3):
    """Rapport attraction entre deux cubes voisins / poids d'un cube (doit être > 1 pour qu'ils restent soudés)."""
    c, w, d = cote * unite, paroi * unite, bille_d * unite
    v_resine = c ** 3 - (c - 2 * w) ** 3
    rho_l = liquide.densite if liquide else 0.0
    poids = ((RHO_RESINE - rho_l) * v_resine + (RHO_NDFEB - rho_l) * math.pi * d ** 3 / 6) * G
    m = moment_bille(d)
    return dict(attraction_N=force_dipoles(m, c), poids_N=poids, rapport=force_dipoles(m, c) / poids,
                champ_voisin_mT=champ_voisin(m, c) * 1e3)

def pince(L_bras, l, e, charniere_e, bille_d, ecart, module=E_RESINE_FLEXIBLE, unite=1e-3):
    """Pince PIN : force de serrage (champ selon l'axe des billes), ouverture des mors (champ perpendiculaire)
    et champ créé par une bille sur l'autre (doit rester < 10 mT pour que le champ des bobines commande)."""
    L, e_, t, d = L_bras * unite, e * unite, charniere_e * unite, bille_d * unite
    r = (ecart + l) * unite
    h = 3 * t
    m = moment_bille(d)
    f_serre, f_ouvre = force_dipoles(m, r, True), force_dipoles(m, r, False)
    I = e_ * t ** 3 / 12
    bras_levier = h + 0.45 * L                       # de la charnière à la bille
    theta = f_ouvre * bras_levier * h / (module * I)   # rotation de la charnière (petits angles)
    return dict(serrage_N=f_serre * (bras_levier / (h + L)), ouverture_mm=2 * theta * (h + L) / unite,
                champ_voisin_mT=champ_voisin(m, r) * 1e3, angle_deg=math.degrees(theta))
