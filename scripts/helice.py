#!/usr/bin/env python3
"""Générateur paramétrique de microrobots hélicoïdaux (STL binaire, unités µm).

Exemples :
    python3 helice.py robot.stl                       # Hélice v1 par défaut
    python3 helice.py robot.stl --longueur 150 --tours 4
    python3 helice.py lot.stl --matrice 10 --pas-matrice 150   # 100 robots sur un même fichier
Sans dépendance externe (Python 3.8+).
"""
import argparse, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from formes import nageur, deplacer, ecrire_stl
from dataclasses import dataclass, asdict

@dataclass
class Helice:
    longueur: float = 100.0      # µm, tête comprise
    diametre: float = 30.0       # µm, diamètre extérieur de l'hélice
    filament: float = 6.0        # µm, diamètre du filament
    tours: float = 3.0
    tete_d: float = 20.0         # µm, diamètre du disque d'ancrage
    tete_h: float = 6.0          # µm, épaisseur du disque

    @property
    def rayon_centre(self): return (self.diametre - self.filament) / 2
    @property
    def longueur_spires(self): return self.longueur - self.tete_h - self.filament
    @property
    def pas(self): return self.longueur_spires / self.tours

    def verifier(self):
        """Renvoie la liste des problèmes de fabrication (vide = imprimable)."""
        pb = []
        if self.filament < 2.0: pb.append("filament < 2 µm : fragile au développement")
        if self.filament > 0.45 * self.diametre: pb.append("filament trop épais pour le diamètre")
        if self.pas < 1.4 * self.filament: pb.append("pas trop serré : les spires se touchent")
        if self.longueur_spires <= 0: pb.append("longueur trop courte")
        if self.tete_d < self.filament * 2: pb.append("tête trop petite pour ancrer l'hélice")
        return pb

def maillage(h: Helice, dx=0.0, dy=0.0):
    return deplacer(nageur(h.longueur, h.diametre, h.filament, h.tours, h.tete_d, h.tete_h), dx, dy)

# ---------------------------------------------------------------------------
# Estimation de performance : théorie des forces résistives (Gray et Hancock)
# Ordres de grandeur seulement, à recaler sur la première mesure.
MU_EAU = 1.0e-3        # Pa.s
MS_NI = 4.85e5         # A/m, aimantation à saturation du nickel

def performance(h: Helice, champ_mT=5.0, ep_ni_nm=150.0, efficacite_moment=None, mu=MU_EAU):
    """Renvoie vitesse par tour (µm), vitesse à 10 Hz (µm/s), fréquence de décrochage (Hz)."""
    if efficacite_moment is None:
        from simulation import EFFICACITE_HELICE as efficacite_moment   # une seule valeur pour tout le projet
    R, a, lam = h.rayon_centre * 1e-6, h.filament / 2 * 1e-6, h.pas * 1e-6
    L = h.tours * math.hypot(2 * math.pi * R, lam)
    psi = math.atan2(2 * math.pi * R, lam)
    s, c = math.sin(psi), math.cos(psi)
    lg = math.log(2 * lam / a)
    xt = 2 * math.pi * mu / (lg - 0.5)
    xn = 4 * math.pi * mu / (lg + 0.5)
    A = L * (xt * c * c + xn * s * s)
    B = L * (xn - xt) * s * c * R
    D = L * R * R * (xt * s * s + xn * c * c)
    rt = (h.tete_d * h.tete_h * 0.75) ** 0.5 / 2 * 1e-6          # rayon de sphère équivalente
    A_t, D_t = 6 * math.pi * mu * rt, 8 * math.pi * mu * rt ** 3
    v_par_rad = B / (A + A_t)
    D_eff = D + D_t - B * B / (A + A_t)
    V_ni = L * math.pi * a * ep_ni_nm * 1e-9                       # demi-surface métallisée
    m = MS_NI * V_ni * efficacite_moment
    f_dec = m * champ_mT * 1e-3 / (2 * math.pi * D_eff)
    return {"um_par_tour": v_par_rad * 2 * math.pi * 1e6,
            "vitesse_10Hz_um_s": v_par_rad * 2 * math.pi * 10 * 1e6,
            "decrochage_Hz": f_dec,
            "vitesse_max_um_s": v_par_rad * 2 * math.pi * f_dec * 1e6}

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("sortie")
    for k, v in asdict(Helice()).items():
        ap.add_argument("--" + k.replace("_", "-"), type=float, default=v)
    ap.add_argument("--matrice", type=int, default=1, help="n : imprime n x n robots")
    ap.add_argument("--pas-matrice", type=float, default=150.0, help="espacement en µm")
    ap.add_argument("--champ", type=float, default=5.0, help="mT, pour l'estimation")
    a = ap.parse_args()
    h = Helice(a.longueur, a.diametre, a.filament, a.tours, a.tete_d, a.tete_h)
    pb = h.verifier()
    if pb: raise SystemExit("Non imprimable : " + " ; ".join(pb))
    tris = []
    for i in range(a.matrice):
        for j in range(a.matrice):
            tris += maillage(h, i * a.pas_matrice, j * a.pas_matrice)
    ecrire_stl(a.sortie, tris)
    p = performance(h, a.champ)
    print(f"{a.sortie} : {a.matrice**2} robot(s), {len(tris)} triangles, pas {h.pas:.1f} µm")
    print(f"Estimation à {a.champ} mT : {p['um_par_tour']:.1f} µm/tour, {p['vitesse_10Hz_um_s']:.0f} µm/s à 10 Hz, "
          f"décrochage ~{p['decrochage_Hz']:.0f} Hz (à recaler)")

if __name__ == "__main__":
    main()
