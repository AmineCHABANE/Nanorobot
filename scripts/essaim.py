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
    return lignes + ["SEQ RUN"], plan

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("arch", choices=["TRI", "QUA"])
    ap.add_argument("cibles", type=float, nargs="+", help="déplacement de chaque robot, en µm, du plus petit au plus grand")
    ap.add_argument("--direction", type=float, default=0.0)
    ap.add_argument("--champ", type=float, default=2.0, help="mT")
    a = ap.parse_args()
    lignes, plan = commandes(a.arch, a.cibles, a.direction, a.champ)
    print("\n".join(lignes))
    print(f"# durée totale : {sum(abs(t) for _, t in plan):.1f} s", file=sys.stderr)

if __name__ == "__main__":
    main()
