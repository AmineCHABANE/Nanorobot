#!/usr/bin/env python3
"""Recale la simulation sur des mesures réelles.

Mesures : un CSV « frequence_Hz;vitesse_um_s » (une ligne par essai), obtenu en filmant le robot
à plusieurs fréquences (étape 8 de docs/fabrication.md) ou avec `--traces` : un CSV
« frequence_Hz;t_s;x_um;y_um » (positions suivies, par exemple avec controle/pilote_auto).

    python3 scripts/recalage.py mesures.csv --robot FAB-07-NAG-M --champ 5
Renvoie le pas effectif (µm par tour), la fréquence de décrochage mesurée et l'efficacité du moment
magnétique à utiliser à la place des 5 % supposés.
"""
import argparse, csv, json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import simulation as S

def vitesse_modele(f, s, fd):
    """Vitesse moyenne d'un nageur : linéaire sous le décrochage, chute au-delà (modèle d'Adler)."""
    return s * f if f <= fd else s * (f - math.sqrt(f * f - fd * fd))

def ajuster(mesures):
    """mesures : [(f, v)]. Renvoie (s, fd, erreur_rms) par moindres carrés (recherche sur fd, s analytique)."""
    fs = [f for f, _ in mesures]
    meilleur = None
    for k in range(2000):
        fd = min(fs) * 0.5 + (max(fs) * 3 - min(fs) * 0.5) * k / 1999
        g = [vitesse_modele(f, 1.0, fd) for f in fs]
        s = sum(gi * v for gi, (_, v) in zip(g, mesures)) / sum(gi * gi for gi in g)
        err = math.sqrt(sum((s * gi - v) ** 2 for gi, (_, v) in zip(g, mesures)) / len(mesures))
        if meilleur is None or err < meilleur[2]:
            meilleur = (s, fd, err)
    return meilleur

def vitesses_depuis_traces(lignes):
    """Régression linéaire de la distance parcourue en fonction du temps, par fréquence."""
    par_f = {}
    for f, t, x, y in lignes: par_f.setdefault(f, []).append((t, x, y))
    res = []
    for f, pts in sorted(par_f.items()):
        pts.sort(); x0, y0 = pts[0][1], pts[0][2]
        d = [(t, math.hypot(x - x0, y - y0)) for t, x, y in pts]
        tm = sum(t for t, _ in d) / len(d); dm = sum(v for _, v in d) / len(d)
        pente = sum((t - tm) * (v - dm) for t, v in d) / sum((t - tm) ** 2 for t, _ in d)
        res.append((f, pente))
    return res

def recaler(mesures, params, champ_T, efficacite=0.05, **kw):
    mod = S.modele_helice(*params[:6], efficacite_moment=efficacite, **kw)
    s_mod = mod.B / mod.A * 2 * math.pi * 1e6           # µm par tour
    fd_mod = S.frequence_decrochage(mod, champ_T)
    s, fd, err = ajuster(mesures)
    return dict(pas_mesure_um=s, pas_modele_um=s_mod, decrochage_mesure_Hz=fd, decrochage_modele_Hz=fd_mod,
                efficacite_corrigee=efficacite * fd / fd_mod, facteur_propulsion=s / s_mod, erreur_rms_um_s=err)

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mesures"); ap.add_argument("--traces", action="store_true")
    ap.add_argument("--robot", default="FAB-07-NAG-M", help="identifiant du catalogue")
    ap.add_argument("--champ", type=float, default=5.0, help="mT pendant les mesures")
    a = ap.parse_args()
    from catalogue import construire
    params = {r["id"]: p for r, _, p in construire()}[a.robot]
    with open(a.mesures, encoding="utf-8") as f:
        lignes = [[float(c.replace(",", ".")) for c in l] for l in csv.reader(f, delimiter=";") if l and not l[0].startswith(("#", "f"))]
    mesures = vitesses_depuis_traces(lignes) if a.traces else [(l[0], l[1]) for l in lignes]
    r = recaler(mesures, params, a.champ / 1000)
    print(json.dumps({k: round(v, 4) for k, v in r.items()}, ensure_ascii=False, indent=1))
    print(f"\nÀ reporter dans scripts/simulation.py : efficacite_moment={r['efficacite_corrigee']:.3f}", file=sys.stderr)

if __name__ == "__main__":
    main()
