#!/usr/bin/env python3
"""Calcule la séquence de commandes qui envoie chaque robot d'un groupe vers sa propre cible.

    python3 scripts/essaim.py QUA 100 -200 300 -400 --direction 0
Affiche les lignes SEQ à coller dans le moniteur série (ou dans l'interface web), puis SEQ RUN.
Les cibles sont des déplacements en µm le long de la direction de nage (lacet en degrés).
"""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import simulation as S
from catalogue import ARCH, robots_du_groupe

SEQ_MAX, DUREE_MAX_MS = 32, 10 * 60 * 1000      # limites du firmware champ_tournant

def _verifier(lignes):
    """Refuse une séquence que le firmware rejetterait à moitié (étapes ou durée)."""
    adds = [l for l in lignes if l.startswith("SEQ ADD")]
    total = sum(int(l.split()[-1]) for l in adds)
    if len(adds) > SEQ_MAX:
        raise ValueError(f"{len(adds)} étapes : le firmware en accepte {SEQ_MAX}")
    if total > DUREE_MAX_MS:
        raise ValueError(f"manœuvre de {total / 60000:.1f} min : le firmware limite à 10 min, rapprocher les cibles")
    return lignes

def commandes_2d(arch, cibles_xy_um, champ_mT=2.0):
    """Cibles (x, y) en µm dans le repère des bobines : un passage selon x puis un selon y."""
    mods = robots_du_groupe(ARCH[arch]["tailles"]["M"])
    if len(cibles_xy_um) != len(mods):
        raise ValueError(f"{arch} compte {len(mods)} robots : donner {len(mods)} cibles")
    plan = S.planifier_2d(mods, champ_mT / 1000, [(x * 1e-6, y * 1e-6) for x, y in cibles_xy_um])
    lignes = ["SEQ CLEAR"] + [f"SEQ ADD {l:g} 0 {f if t > 0 else -f:.2f} {champ_mT:g} {round(abs(t) * 1000)}"
                              for l, f, t in plan if abs(t) * 1000 >= 1]
    return _verifier(lignes + ["SEQ RUN"]), plan

def commandes(arch, cibles_um, direction=0.0, champ_mT=2.0):
    mods = robots_du_groupe(ARCH[arch]["tailles"]["M"])
    if len(cibles_um) != len(mods):
        raise ValueError(f"{arch} compte {len(mods)} robots : donner {len(mods)} cibles")
    plan, _ = S.planifier(mods, champ_mT / 1000, [c * 1e-6 for c in cibles_um])
    lignes = ["SEQ CLEAR"]
    for f, t in plan:
        if abs(t) * 1000 < 1:
            continue
        lignes.append(f"SEQ ADD {direction:g} 0 {f if t > 0 else -f:.2f} {champ_mT:g} {round(abs(t) * 1000)}")
    return _verifier(lignes + ["SEQ RUN"]), plan

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("arch", choices=["TRI", "QUA"])
    ap.add_argument("cibles", type=float, nargs="+",
                    help="déplacement de chaque robot en µm, du plus petit au plus grand (avec --2d : x1 y1 x2 y2 ...)")
    ap.add_argument("--2d", dest="deux_d", action="store_true", help="cibles en 2D")
    ap.add_argument("--direction", type=float, default=0.0)
    ap.add_argument("--champ", type=float, default=2.0, help="mT")
    a = ap.parse_args()
    if a.deux_d:
        lignes, plan = commandes_2d(a.arch, list(zip(a.cibles[::2], a.cibles[1::2])), a.champ)
        duree = sum(abs(p[-1]) for p in plan)
    else:
        lignes, plan = commandes(a.arch, a.cibles, a.direction, a.champ)
        duree = sum(abs(t) for _, t in plan)
    print("\n".join(lignes))
    print(f"# durée totale : {duree:.1f} s", file=sys.stderr)

if __name__ == "__main__":
    main()
