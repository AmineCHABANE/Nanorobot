#!/usr/bin/env python3
"""Caractérisation automatique d'un robot : balayage en fréquence filmé, puis recalage de la simulation.

Le banc envoie une suite de fréquences ; à chaque palier le robot nage dans un sens puis l'autre
(il reste dans le champ de la caméra) ; la caméra suit sa position ; on en tire la vitesse à chaque
fréquence, la fréquence de décrochage mesurée et l'efficacité magnétique à reporter dans la simulation
(scripts/recalage.py). Les résultats servent aussi à choisir les fréquences d'un essai d'essaim.

    python3 controle/pilote_auto/caracteriser.py --port /dev/ttyUSB0 --um-par-px 2.5 --robot FAB-07-NAG-M
    python3 controle/pilote_auto/caracteriser.py --traces traces.csv --robot FAB-07-NAG-M   # rejouer un film déjà suivi

Sécurité : durée totale bornée (le firmware coupe à 10 min), OFF entre deux paliers et à la fin,
même en cas d'erreur ou d'interruption.
"""
import argparse, csv, json, os, sys, time

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
sys.path.insert(0, os.path.join(ICI, "..", "..", "scripts"))
from recalage import ajuster, vitesses_depuis_traces, recaler  # noqa: E402

DUREE_MAX_S = 9 * 60          # marge sous la coupure de 10 min du firmware


def plan_balayage(f_min=1.0, f_max=60.0, paliers=12, duree_s=4.0, repos_s=1.0):
    """Fréquences en progression géométrique ; chaque palier = aller (+f) puis retour (-f).
    Renvoie [(f_signe, durée_s)] et refuse un plan plus long que DUREE_MAX_S."""
    if not (0 < f_min < f_max <= 60 and paliers >= 3 and duree_s > 0):
        raise ValueError("balayage invalide : 0 < f_min < f_max <= 60 Hz, au moins 3 paliers")
    r = (f_max / f_min) ** (1 / (paliers - 1))
    plan = []
    for k in range(paliers):
        f = round(f_min * r ** k, 2)
        plan += [(f, duree_s), (-f, duree_s)]
    total = sum(d for _, d in plan) + repos_s * len(plan)
    if total > DUREE_MAX_S:
        raise ValueError(f"balayage de {total / 60:.1f} min : réduire les paliers ou leur durée")
    return plan


def commandes(plan, champ_mT=5.0, direction=0.0):
    """Lignes série pour chaque étape (le firmware v0.6 accepte des fréquences jusqu'à 60 Hz)."""
    etapes = []
    for f, d in plan:
        etapes.append(([f"B {champ_mT:g}", f"DIR {direction:g} 0", f"SENS {1 if f > 0 else -1}",
                        f"F {abs(f):g}", "ON"], d))
    return etapes


def analyser(traces, robot_params=None, champ_mT=5.0, efficacite=None):
    """traces : [(f, t_s, x_um, y_um)] (f signée ou non). Fusionne aller et retour, ajuste le modèle d'Adler.
    Renvoie un dict prêt à enregistrer en JSON."""
    par_f = {}
    for f, v in vitesses_depuis_traces([(f, t, x, y) for f, t, x, y in traces]):
        par_f.setdefault(abs(f), []).append(abs(v))
    mesures = sorted((f, sum(vs) / len(vs)) for f, vs in par_f.items())
    if len(mesures) < 3:
        raise ValueError("au moins 3 fréquences mesurées sont nécessaires")
    s, fd, err = ajuster(mesures)
    res = dict(mesures=[dict(f_Hz=f, v_um_s=round(v, 3)) for f, v in mesures],
               pas_um_par_tour=round(s, 4), decrochage_Hz=round(fd, 2), erreur_rms_um_s=round(err, 3),
               frequence_conseillee_Hz=round(min(0.7 * fd, 60.0), 2),
               decrochage_hors_balayage=fd > max(f for f, _ in mesures))
    if robot_params is not None:
        kw = {} if efficacite is None else dict(efficacite=efficacite)
        r = recaler(mesures, robot_params, champ_mT / 1000, **kw)
        res["efficacite_corrigee"] = round(r["efficacite_corrigee"], 4)
        res["facteur_propulsion"] = round(r["facteur_propulsion"], 3)
    return res


def executer(port, camera, plan_cmd, um_par_px, detecter, attente_s=1.0):  # pragma: no cover (matériel)
    """Boucle matérielle : envoie chaque étape, suit le robot, renvoie les traces."""
    import cv2, serial
    ser = serial.Serial(port, 115200, timeout=0.1); time.sleep(2)
    cam = cv2.VideoCapture(camera)
    traces = []
    try:
        for lignes, duree in plan_cmd:
            f = float(lignes[3].split()[1]) * (1 if lignes[2].endswith(" 1") else -1)
            for l in lignes: ser.write((l + "\n").encode())
            t0 = time.time()
            while time.time() - t0 < duree:
                ok, img = cam.read()
                if not ok: raise RuntimeError("caméra perdue")
                pos = detecter(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY))
                if pos: traces.append((f, time.time() - t0, pos[0] * um_par_px, pos[1] * um_par_px))
            ser.write(b"OFF\n"); time.sleep(attente_s)
    finally:
        ser.write(b"OFF\n"); cam.release(); ser.close()
    return traces


def main():  # pragma: no cover
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--port"); ap.add_argument("--camera", type=int, default=0)
    ap.add_argument("--traces", help="CSV f;t_s;x_um;y_um déjà enregistré (pas de matériel)")
    ap.add_argument("--um-par-px", type=float, default=1.0)
    ap.add_argument("--champ", type=float, default=5.0, help="mT")
    ap.add_argument("--f-min", type=float, default=1.0); ap.add_argument("--f-max", type=float, default=60.0)
    ap.add_argument("--paliers", type=int, default=12); ap.add_argument("--duree", type=float, default=4.0)
    ap.add_argument("--robot", help="identifiant du catalogue, pour recaler la simulation")
    ap.add_argument("--sortie", default="caracterisation.json")
    a = ap.parse_args()
    if a.traces:
        with open(a.traces, encoding="utf-8") as fh:
            traces = [tuple(float(c.replace(",", ".")) for c in l) for l in csv.reader(fh, delimiter=";")
                      if l and not l[0].startswith(("#", "f"))]
    else:
        if not a.port: raise SystemExit("--port ou --traces obligatoire")
        from pilote_auto import detecter
        plan = plan_balayage(a.f_min, a.f_max, a.paliers, a.duree)
        traces = executer(a.port, a.camera, commandes(plan, a.champ), a.um_par_px, detecter)
        with open(a.sortie.replace(".json", "-traces.csv"), "w", encoding="utf-8") as fh:
            fh.write("f_Hz;t_s;x_um;y_um\n" + "".join(f"{f};{t:.3f};{x:.2f};{y:.2f}\n" for f, t, x, y in traces))
    params = None
    if a.robot:
        from catalogue import construire
        params = {r["id"]: p for r, _, p in construire()}[a.robot]
    res = analyser(traces, params, a.champ)
    with open(a.sortie, "w", encoding="utf-8") as fh: json.dump(res, fh, ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != "mesures"}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
