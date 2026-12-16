#!/usr/bin/env python3
"""Essaim en boucle fermée (v0.8) : chaque robot est ramené vers sa cible malgré les erreurs du modèle.

En boucle ouverte (`essaim.py`), une erreur de 20 % sur l'aimantation d'un robot se retrouve telle
quelle dans sa position finale. Ici, à chaque tour : on mesure les positions (caméra, suivi multi-robots
de `controle/pilote_auto`), on recalcule le plan pour ce qui reste à parcourir, on n'en exécute qu'une
fraction, puis on recommence. L'erreur décroît alors d'un tour à l'autre tant que le modèle reste juste
à mieux que 1/fraction près, ce qui couvre largement les écarts réels d'impression et de dépôt.

Utilisation avec le banc : `boucle_fermee(modeles, champ_T, cibles, mesurer, appliquer)` où
`mesurer()` renvoie les positions (m) et `appliquer(plan)` envoie la séquence SEQ et attend sa fin.
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import simulation as S


def boucle_fermee(modeles, champ_T, cibles, mesurer, appliquer, iterations=8, fraction=0.7,
                  tolerance=2e-6, f_max=60.0, deux_d=False):
    """cibles : [x] (1D) ou [(x, y)] (2D), en m. Renvoie l'historique [(positions, erreur_max)]."""
    if not 0 < fraction <= 1:
        raise ValueError("fraction entre 0 et 1")
    historique = []
    for _ in range(iterations + 1):
        pos = mesurer()
        if deux_d:
            reste = [(c[0] - p[0], c[1] - p[1]) for c, p in zip(cibles, pos)]
            err = max(math.hypot(*r) for r in reste)
        else:
            reste = [c - p for c, p in zip(cibles, pos)]
            err = max(abs(r) for r in reste)
        historique.append((pos, err))
        if err <= tolerance or len(historique) > iterations:
            break
        if deux_d:
            plan = [(l, f, t * fraction) for l, f, t in S.planifier_2d(modeles, champ_T, reste, f_max)]
        else:
            plan = [(f, t * fraction) for f, t in S.planifier(modeles, champ_T, reste, f_max)[0]]
        appliquer(plan)
    return historique


class BancSimule:
    """Banc virtuel pour essayer la boucle : robots « réels » différents du modèle, mesure bruitée."""
    def __init__(self, reels, champ_T, bruit=0.0, graine=1, deux_d=False):
        import random
        self.reels, self.champ_T, self.deux_d = reels, champ_T, deux_d
        self.rng = random.Random(graine); self.bruit = bruit
        self.pos = [(0.0, 0.0) if deux_d else 0.0 for _ in reels]
        self.duree_totale = 0.0

    def mesurer(self):
        b = lambda: self.rng.gauss(0, self.bruit)
        return [(x + b(), y + b()) for x, y in self.pos] if self.deux_d else [p + b() for p in self.pos]

    def appliquer(self, plan):
        if self.deux_d:
            d = S.executer_2d(self.reels, self.champ_T, plan)
            self.pos = [(p[0] + q[0], p[1] + q[1]) for p, q in zip(self.pos, d)]
            self.duree_totale += sum(abs(t) for _, _, t in plan)
        else:
            d = S.executer(self.reels, self.champ_T, plan)
            self.pos = [p + q for p, q in zip(self.pos, d)]
            self.duree_totale += sum(abs(t) for _, t in plan)
