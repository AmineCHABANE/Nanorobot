#!/usr/bin/env python3
"""Nanorobot, l'outil tout-en-un (Windows, macOS, Linux).

Onglets : Catalogue (chercher, voir, exporter les STL) · Hélice sur mesure · Bobines · Essaim ·
Caractérisation · Missions NU-1 (vérifier, simuler, traduire en séquence pour le banc) · Pilotage (ouvre l'interface de pilotage du banc dans Chrome ou Edge).

Lancer depuis les sources : python appli/nanorobot.py
Sous Windows, la version compilée Nanorobot.exe se télécharge depuis l'onglet Actions ou Releases du dépôt.

La partie « logique » (fonctions sans interface graphique) est testée dans tests/test_appli.py ;
l'interface Tkinter ne fait qu'appeler ces fonctions.
"""
import os, pathlib, sys, webbrowser

# ------------------------------------------------------------------ chemins (sources ou exe PyInstaller)
if getattr(sys, "frozen", False):
    RACINE = sys._MEIPASS                                      # dossier temporaire de l'exe
else:
    RACINE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
for sous in ("scripts", os.path.join("controle", "pilote_auto"), os.path.join("controle", "calcul")):
    sys.path.insert(0, os.path.join(RACINE, sous))

VERSION = "0.10"


# ================================================================== logique (testée)
_CACHE = {}

def robots():
    """Tous les robots du catalogue : [(fiche, architecture, paramètres)]."""
    if "robots" not in _CACHE:
        from catalogue import construire
        _CACHE["robots"] = construire()
    return _CACHE["robots"]

def domaines():
    return sorted({r["domaine"] for r, _, _ in robots()})

def chercher(texte="", domaine="", imprimables_seulement=False):
    """Filtre le catalogue sur un texte (identifiant, usage, architecture) et un domaine."""
    t = texte.strip().lower()
    res = []
    for r, a, p in robots():
        if domaine and r["domaine"] != domaine:
            continue
        if imprimables_seulement and not r["imprimable"]:
            continue
        if t and t not in " ".join(str(r[k]) for k in ("id", "usage", "architecture", "dimensions")).lower():
            continue
        res.append(r)
    return res

def fiche_texte(identifiant):
    r = next(r for r, _, _ in robots() if r["id"] == identifiant)
    noms = [("usage", "Usage"), ("domaine", "Domaine"), ("architecture", "Architecture"), ("taille", "Taille"),
            ("dimensions", "Dimensions"), ("fabrication", "Fabrication"), ("pilotage", "Pilotage"),
            ("liquide", "Liquide"), ("champ_mT", "Champ (mT)"), ("frequence_utile_Hz", "Fréquence utile (Hz)"),
            ("decrochage_Hz", "Décrochage (Hz)"), ("vitesse_utile", "Vitesse"), ("reynolds", "Reynolds"),
            ("fonctionnalisation", "Fonctionnalisation"), ("maturite", "Maturité"), ("surete", "Sûreté")]
    return f"{r['id']}\n\n" + "\n".join(f"{n} : {r[k]}" for k, n in noms if r.get(k) not in ("", None))

def exporter_stl(identifiants, dossier, progression=None):
    """Écrit un STL (union booléenne) par robot imprimable demandé. Renvoie la liste des fichiers écrits."""
    import formes as F
    from catalogue import ARCH
    os.makedirs(dossier, exist_ok=True)
    par_id = {r["id"]: (r, a, p) for r, a, p in robots()}
    ecrits, cache = [], {}
    for k, i in enumerate(identifiants):
        r, a, p = par_id[i]
        if not r["imprimable"]:
            continue
        if (a, p) not in cache:
            cache[(a, p)] = F.unir(ARCH[a]["forme"](*p))
        chemin = os.path.join(dossier, i + ".stl")
        F.ecrire_stl(chemin, cache[(a, p)], i)
        ecrits.append(chemin)
        if progression: progression(k + 1, len(identifiants))
    return ecrits

def helice_sur_mesure(longueur, diametre, filament, tours, tete_d, tete_h, champ_mT, chemin=None):
    """Vérifie une hélice, estime ses performances et écrit son STL si elle est imprimable."""
    import helice as H
    from formes import ecrire_stl
    h = H.Helice(longueur, diametre, filament, tours, tete_d, tete_h)
    problemes = h.verifier()
    perf = None if problemes else H.performance(h, champ_mT)
    if chemin and not problemes:
        ecrire_stl(chemin, H.maillage(h), "helice-sur-mesure")
    return problemes, perf

def bobines(champ_mT=10, rayon_mm=30, frequence_Hz=30, courant_max_A=3.0, spires_max=600):
    from bobines_helmholtz import dimensionner
    return dimensionner(champ_mT, rayon_mm, frequence_Hz, courant_max_A, spires_max)

def essaim(arch, cibles, deux_d=False, champ_mT=2.0):
    """Séquence SEQ à coller dans l'interface de pilotage. cibles en µm (x1 y1 x2 y2 ... en 2D)."""
    import essaim as E
    if deux_d:
        lignes, _ = E.commandes_2d(arch, list(zip(cibles[::2], cibles[1::2])), champ_mT)
    else:
        lignes, _ = E.commandes(arch, cibles, 0.0, champ_mT)
    return "\n".join(lignes)

def caracteriser_csv(chemin_csv, robot_id="", champ_mT=5.0):
    import csv
    from caracteriser import analyser
    with open(chemin_csv, encoding="utf-8") as fh:
        traces = [tuple(float(c.replace(",", ".")) for c in l) for l in csv.reader(fh, delimiter=";")
                  if l and not l[0].strip().startswith(("#", "f"))]
    params = None
    if robot_id:
        params = {r["id"]: p for r, _, p in robots()}[robot_id]
    return analyser(traces, params, champ_mT)

def missions_disponibles():
    """Missions NU-1 livrées avec l'outil : [(identifiant, titre, chemin)]."""
    import missions as M
    res = []
    for f in M.lister_missions():
        m = M.charger_json(f)
        res.append((m["id"], m["titre"], f))
    return res

def executer_mission(chemin, tirages=30, chemin_svg=None):
    """Vérifie et simule une mission NU-1 (fichier livré ou écrit par l'utilisateur).

    Renvoie (texte du rapport, blocs SEQ pour le banc). Une mission refusée par les garde-fous
    de sûreté donne un rapport « REFUSÉE » et aucun bloc."""
    import missions as M
    m = M.charger_json(chemin)
    try:
        sim = M.Simulateur(m)
        r = sim.executer()
    except M.MissionInvalide as e:
        return f"REFUSÉE : {e}", []
    stats = M.simuler_repete(m, n=tirages)
    pessimiste = M.simuler_repete(m, n=tirages, facteur_prise=0.5)["taux_moyen"]
    blocs = M.sequence_banc(m, r)
    lignes = [m["titre"], "", f"Besoin : {m['besoin']}", f"Robot : {m['corps']['robot']}, outil : {m['outil']}",
              f"Commande : {m['commande']['champ_mT']} mT, {m['commande'].get('frequence_Hz', 2)} Hz", "",
              f"Durée simulée : {r.duree_s / 60:.1f} min ({r.pauses} pause(s) de refroidissement)",
              f"Distance : {r.distance_mm:.0f} mm à {r.vitesse_mm_s:.2f} mm/s",
              f"Objets : {r.objets_deposes}/{r.objets_cibles}",
              f"Réussite sur {tirages} tirages : {stats['taux_moyen'] * 100:.0f} % (pessimiste {pessimiste * 100:.0f} %)"]
    lignes += [f"Mesure : {x}" for x in r.mesures]
    lignes += [f"Attention : {a}" for a in r.avertissements]
    lignes += ["", f"Séquence banc : {len(blocs)} bloc(s) SEQ (trajets seulement, boucle ouverte ; "
               "gestes d'outil à la main ou par le pilote automatique)."]
    if chemin_svg:
        with open(chemin_svg, "w", encoding="utf-8") as fo:
            fo.write(M.svg(m, r, sim))
        lignes.append(f"Carte SVG écrite : {chemin_svg}")
    return "\n".join(lignes), blocs

def chemin_pilote():
    return os.path.join(RACINE, "controle", "web", "pilote.html")


# ================================================================== interface Tkinter
def interface():  # pragma: no cover (interface graphique)
    import json, threading
    import tkinter as tk
    from tkinter import ttk, filedialog, messagebox

    fen = tk.Tk()
    fen.title(f"Nanorobot {VERSION} : microrobots magnétiques imprimables")
    fen.geometry("1000x680")
    onglets = ttk.Notebook(fen); onglets.pack(fill="both", expand=True)

    def cadre(nom):
        f = ttk.Frame(onglets, padding=10); onglets.add(f, text=nom); return f

    def champ(parent, ligne, texte, valeur, largeur=10):
        ttk.Label(parent, text=texte).grid(row=ligne, column=0, sticky="w", pady=2)
        v = tk.StringVar(value=str(valeur)); ttk.Entry(parent, textvariable=v, width=largeur).grid(row=ligne, column=1, sticky="w")
        return v

    def nombre(v):
        return float(v.get().replace(",", "."))

    # ---- Catalogue
    c = cadre("Catalogue")
    haut = ttk.Frame(c); haut.pack(fill="x")
    texte = tk.StringVar(); dom = tk.StringVar(value=""); impr = tk.BooleanVar(value=True)
    ttk.Label(haut, text="Recherche").pack(side="left")
    ttk.Entry(haut, textvariable=texte, width=30).pack(side="left", padx=4)
    ttk.Combobox(haut, textvariable=dom, values=[""] + domaines(), width=28, state="readonly").pack(side="left", padx=4)
    ttk.Checkbutton(haut, text="imprimables seulement", variable=impr).pack(side="left", padx=4)
    milieu = ttk.Panedwindow(c, orient="horizontal"); milieu.pack(fill="both", expand=True, pady=6)
    arbre = ttk.Treeview(milieu, columns=("usage", "vitesse"), show="tree headings", selectmode="extended")
    arbre.heading("#0", text="Identifiant"); arbre.heading("usage", text="Usage"); arbre.heading("vitesse", text="Vitesse simulée")
    arbre.column("#0", width=170); arbre.column("usage", width=330); arbre.column("vitesse", width=150)
    detail = tk.Text(milieu, wrap="word", width=40)
    milieu.add(arbre, weight=3); milieu.add(detail, weight=2)
    compte = ttk.Label(c); compte.pack(anchor="w")

    def rafraichir(*_):
        arbre.delete(*arbre.get_children())
        res = chercher(texte.get(), dom.get(), impr.get())
        for r in res:
            arbre.insert("", "end", iid=r["id"], text=r["id"], values=(r["usage"], r["vitesse_utile"]))
        compte.config(text=f"{len(res)} robots")
    def voir(_):
        sel = arbre.selection()
        if sel:
            detail.delete("1.0", "end"); detail.insert("1.0", fiche_texte(sel[0]))
    def exporter():
        ids = list(arbre.selection()) or list(arbre.get_children())
        d = filedialog.askdirectory(title="Dossier où écrire les STL")
        if not d: return
        def tache():
            ecrits = exporter_stl(ids, d, lambda k, n: compte.config(text=f"Export {k}/{n}..."))
            compte.config(text=f"{len(ecrits)} fichiers STL écrits dans {d}")
        threading.Thread(target=tache, daemon=True).start()
    texte.trace_add("write", rafraichir); dom.trace_add("write", rafraichir); impr.trace_add("write", rafraichir)
    arbre.bind("<<TreeviewSelect>>", voir)
    ttk.Button(c, text="Exporter les STL (sélection, ou toute la liste)", command=exporter).pack(anchor="e")
    rafraichir()

    # ---- Hélice sur mesure
    h = cadre("Hélice sur mesure")
    vals = [champ(h, i, t, v) for i, (t, v) in enumerate([("Longueur (µm)", 100), ("Diamètre (µm)", 30), ("Filament (µm)", 6),
                                                          ("Tours", 3), ("Disque : diamètre (µm)", 20), ("Disque : épaisseur (µm)", 6),
                                                          ("Champ (mT)", 5)])]
    sortie_h = tk.Text(h, height=12, width=80); sortie_h.grid(row=9, column=0, columnspan=3, pady=8)
    def calculer_helice(ecrire):
        try:
            x = [nombre(v) for v in vals]
            chemin = filedialog.asksaveasfilename(defaultextension=".stl", filetypes=[("STL", "*.stl")]) if ecrire else None
            pb, perf = helice_sur_mesure(*x, chemin=chemin)
        except Exception as e:
            messagebox.showerror("Nanorobot", str(e)); return
        sortie_h.delete("1.0", "end")
        if pb: sortie_h.insert("1.0", "Non imprimable :\n- " + "\n- ".join(pb))
        else:
            sortie_h.insert("1.0", "\n".join([f"Avance par tour : {perf['um_par_tour']:.2f} µm",
                f"Vitesse à 10 Hz : {perf['vitesse_10Hz_um_s']:.1f} µm/s",
                f"Fréquence de décrochage : {perf['decrochage_Hz']:.1f} Hz",
                f"Vitesse max : {perf['vitesse_max_um_s']:.1f} µm/s"] + ([f"STL écrit : {chemin}"] if chemin else [])))
    ttk.Button(h, text="Calculer", command=lambda: calculer_helice(False)).grid(row=8, column=0, sticky="w")
    ttk.Button(h, text="Calculer et enregistrer le STL", command=lambda: calculer_helice(True)).grid(row=8, column=1, sticky="w")

    # ---- Bobines
    b = cadre("Bobines")
    vb = [champ(b, i, t, v) for i, (t, v) in enumerate([("Champ visé (mT)", 10), ("Rayon (mm)", 30), ("Fréquence max (Hz)", 30),
                                                        ("Courant max (A)", 3), ("Spires max", 600)])]
    sortie_b = ttk.Treeview(b, columns=("fil", "spires", "courant", "tension", "puissance", "masse"), show="headings", height=10)
    for k, t in zip(("fil", "spires", "courant", "tension", "puissance", "masse"),
                    ("Fil (mm)", "Spires", "Courant (A)", "Tension (V)", "Puissance (W)", "Cuivre (g)")):
        sortie_b.heading(k, text=t); sortie_b.column(k, width=110)
    sortie_b.grid(row=7, column=0, columnspan=3, pady=8)
    def calculer_bobines():
        sortie_b.delete(*sortie_b.get_children())
        for s in bobines(*[nombre(v) for v in vb[:4]], int(nombre(vb[4]))):
            sortie_b.insert("", "end", values=(s["fil"], s["spires"], f"{s['courant']:.2f}", f"{s['tension']:.1f}",
                                               f"{s['puissance']:.1f}", f"{s['masse']:.0f}"))
    ttk.Button(b, text="Dimensionner une paire", command=calculer_bobines).grid(row=6, column=0, sticky="w")

    # ---- Essaim
    e = cadre("Essaim")
    arch = tk.StringVar(value="TRI"); deux = tk.BooleanVar(value=False)
    ttk.Label(e, text="Groupe").grid(row=0, column=0, sticky="w")
    ttk.Combobox(e, textvariable=arch, values=["TRI", "QUA"], width=8, state="readonly").grid(row=0, column=1, sticky="w")
    cibles = champ(e, 1, "Cibles en µm (x1 x2 ... ou x1 y1 x2 y2 ... en 2D)", "100 -200 300", 40)
    ttk.Checkbutton(e, text="2D", variable=deux).grid(row=2, column=1, sticky="w")
    sortie_e = tk.Text(e, height=18, width=90); sortie_e.grid(row=4, column=0, columnspan=3, pady=8)
    def calculer_essaim():
        try:
            txt = essaim(arch.get(), [float(x.replace(",", ".")) for x in cibles.get().split()], deux.get())
        except Exception as err:
            messagebox.showerror("Nanorobot", str(err)); return
        sortie_e.delete("1.0", "end"); sortie_e.insert("1.0", txt)
        fen.clipboard_clear(); fen.clipboard_append(txt)
    ttk.Button(e, text="Calculer la séquence (copiée dans le presse-papiers)", command=calculer_essaim).grid(row=3, column=0, sticky="w")

    # ---- Caractérisation
    k = cadre("Caractérisation")
    ttk.Label(k, text="Fichier de traces CSV (f;t_s;x_um;y_um) produit par caracteriser.py ou le suivi vidéo").grid(row=0, column=0, columnspan=3, sticky="w")
    robot = champ(k, 1, "Robot du catalogue (facultatif)", "FAB-07-NAG-M", 20)
    champ_k = champ(k, 2, "Champ pendant la mesure (mT)", 5)
    sortie_k = tk.Text(k, height=18, width=90); sortie_k.grid(row=4, column=0, columnspan=3, pady=8)
    def analyser_csv():
        f = filedialog.askopenfilename(filetypes=[("CSV", "*.csv"), ("Tous", "*.*")])
        if not f: return
        try:
            res = caracteriser_csv(f, robot.get().strip(), nombre(champ_k))
        except Exception as err:
            messagebox.showerror("Nanorobot", str(err)); return
        sortie_k.delete("1.0", "end"); sortie_k.insert("1.0", json.dumps(res, ensure_ascii=False, indent=1))
    ttk.Button(k, text="Ouvrir et analyser", command=analyser_csv).grid(row=3, column=0, sticky="w")

    # ---- Missions NU-1
    mi = cadre("Missions NU-1")
    ttk.Label(mi, wraplength=900, justify="left", text=(
        "Une mission décrit un travail utile (eau propre, labo, diagnostic...) pour le robot universel NU-1. "
        "L'outil vérifie les règles de sûreté, simule la mission, puis la traduit en blocs SEQ à coller "
        "dans l'interface de pilotage. Vous pouvez aussi ouvrir votre propre fichier mission (.json).")).pack(anchor="w")
    liste_m = missions_disponibles()
    choix_m = tk.StringVar(value=liste_m[0][0] if liste_m else "")
    ligne_m = ttk.Frame(mi); ligne_m.pack(fill="x", pady=6)
    ttk.Combobox(ligne_m, textvariable=choix_m, values=[i for i, _, _ in liste_m], width=32, state="readonly").pack(side="left")
    sortie_m = tk.Text(mi, height=24, width=110); sortie_m.pack(fill="both", expand=True)
    blocs_m = []
    def lancer_mission(chemin, svg=False):
        chemin_svg = filedialog.asksaveasfilename(defaultextension=".svg", filetypes=[("SVG", "*.svg")]) if svg else None
        try:
            txt, blocs = executer_mission(chemin, chemin_svg=chemin_svg or None)
        except Exception as err:
            messagebox.showerror("Nanorobot", str(err)); return
        blocs_m[:] = blocs
        sortie_m.delete("1.0", "end")
        sortie_m.insert("1.0", txt + "\n\n" + "\n\n".join("\n".join(b) for b in blocs))
    def chemin_choisi():
        return next(f for i, _, f in liste_m if i == choix_m.get())
    def ouvrir_mission():
        f = filedialog.askopenfilename(filetypes=[("Mission", "*.json"), ("Tous", "*.*")])
        if f: lancer_mission(f)
    def copier_bloc():
        if blocs_m:
            fen.clipboard_clear(); fen.clipboard_append("\n".join(blocs_m[0]))
    ttk.Button(ligne_m, text="Simuler", command=lambda: lancer_mission(chemin_choisi())).pack(side="left", padx=4)
    ttk.Button(ligne_m, text="Simuler et enregistrer la carte", command=lambda: lancer_mission(chemin_choisi(), True)).pack(side="left", padx=4)
    ttk.Button(ligne_m, text="Ouvrir ma mission...", command=ouvrir_mission).pack(side="left", padx=4)
    ttk.Button(ligne_m, text="Copier le 1er bloc SEQ", command=copier_bloc).pack(side="left", padx=4)

    # ---- Pilotage
    p = cadre("Pilotage")
    ttk.Label(p, wraplength=800, justify="left", text=(
        "Le banc se pilote depuis Chrome ou Edge (liaison série WebSerial) : branchez l'ESP32 en USB, "
        "ouvrez l'interface puis cliquez sur « Connecter ». Échap ou le bouton rouge coupent le champ. "
        "Collez les séquences de l'onglet Essaim dans l'onglet Séquence de l'interface.")).pack(anchor="w")
    ttk.Button(p, text="Ouvrir l'interface de pilotage", command=lambda: webbrowser.open(pathlib.Path(chemin_pilote()).as_uri())).pack(anchor="w", pady=8)
    ttk.Label(p, text="Sûreté : aucun robot n'a d'énergie embarquée ; couper le champ arrête tout.").pack(anchor="w")

    fen.mainloop()


def verifier():
    """Contrôle sans interface (utilisé par la CI sur l'exe Windows) : code de sortie 0 si tout marche."""
    import tempfile
    assert len(chercher()) >= 300
    with tempfile.TemporaryDirectory() as d:
        assert exporter_stl([chercher("CUB")[0]["id"]], d)
    assert helice_sur_mesure(100, 30, 6, 3, 20, 6, 5)[0] == []
    assert bobines()
    assert essaim("TRI", [100, -200, 300]).startswith("SEQ CLEAR")
    assert os.path.exists(chemin_pilote())
    ms = missions_disponibles()
    assert len(ms) >= 5
    txt, blocs = executer_mission(ms[0][2], tirages=3)
    assert not txt.startswith("REFUSÉE") and blocs and blocs[0][0] == "SEQ CLEAR"
    return 0


if __name__ == "__main__":  # pragma: no cover
    if "--verifier" in sys.argv:
        sys.exit(verifier())
    interface()
