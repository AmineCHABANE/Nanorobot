#!/usr/bin/env python3
"""Génère le catalogue des robots (JSON + CSV) et, en option, tous les fichiers STL.

    python3 scripts/catalogue.py                 # catalogue seul
    python3 scripts/catalogue.py --stl build/stl # catalogue + un STL par robot imprimable
Chaque robot = un usage (domaine de la vie) x une architecture x une taille.
Version 0 : tous les paramètres sont des points de départ à améliorer par l'essai.
"""
import argparse, csv, json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import formes as F
import simulation as S

# ------------------------------------------------------------------ architectures
ARCH = {
 "NAG": dict(nom="Nageur hélicoïdal", forme=F.nageur, unite="µm", pilotage="Champ magnétique tournant 5-10 mT, 1-60 Hz",
             fabrication="Deux photons (IP-S, 25x) + Ni 150 nm / Ti 20 nm",
             tailles={"S": (60, 15, 3, 3, 12, 4), "M": (100, 30, 6, 3, 20, 6), "L": (200, 50, 8, 4, 36, 8)}),
 "CAG": dict(nom="Nageur à cage de transport", forme=F.nageur_cage, unite="µm", pilotage="Champ magnétique tournant 5-10 mT",
             fabrication="Deux photons (IP-S, 25x) + Ni / Ti ; cage chargée après impression",
             tailles={"S": (80, 20, 4, 3, 14, 5, 25, 2), "M": (120, 30, 5, 3, 20, 6, 40, 3), "L": (200, 50, 8, 4, 36, 8, 70, 4)}),
 "FOU": dict(nom="Nageur à fourche", forme=F.nageur_fourche, unite="µm", pilotage="Champ tournant pour avancer, champ fixe pour viser",
             fabrication="Deux photons (IP-S, 25x) + Ni / Ti",
             tailles={"S": (80, 20, 4, 3, 14, 5, 12, 15, 2.5), "M": (120, 30, 5, 3, 20, 6, 20, 25, 3), "L": (200, 50, 8, 4, 36, 8, 40, 45, 4)}),
 "CUL": dict(nom="Culbuteur (microtumbler)", forme=F.culbuteur, unite="µm", pilotage="Champ tournant 2-20 mT, 1-10 Hz, roule sur une surface",
             fabrication="Deux photons (IP-Q ou IP-S) + Ni, ou résine chargée en particules NdFeB",
             tailles={"S": (100, 50, 15), "M": (200, 100, 30), "L": (400, 200, 50)}),
 "BRO": dict(nom="Rouleau-brosse", forme=F.rouleau_brosse, unite="µm", pilotage="Champ tournant perpendiculaire à l'axe, 1-20 Hz",
             fabrication="Deux photons (IP-S, 25x) + Ni / Ti",
             tailles={"S": (100, 40, 8, 10, 2.5), "M": (150, 60, 10, 15, 3), "L": (300, 120, 12, 30, 5)}),
 "MIL": dict(nom="Millirobot à aimant", forme=F.millirobot, unite="mm", pilotage="Aimant permanent ou bobines 5 mT, 0,5-5 Hz, dans la glycérine (bas Reynolds)",
             fabrication="Imprimante résine de bureau (MSLA, 25-50 µm) + aimant NdFeB collé",
             tailles={"S": (8, 3, 0.8, 3, 2, 1), "M": (12, 4, 1, 3, 3, 1.5), "L": (20, 6, 1.4, 4, 5, 2)}),
 "ADN": dict(nom="Nanorobot origami ADN", forme=None, unite="nm", pilotage="Clé moléculaire (aptamère), lumière, pH",
             fabrication="Origami ADN : brin M13 + ~200 agrafes, conception caDNAno, vérification oxDNA",
             tailles={"S": (40,), "M": (60,), "L": (100,)}),
 "OPT": dict(nom="Disque optique poussé par la lumière", forme=None, unite="µm", pilotage="Laser polarisé, la polarisation dirige",
             fabrication="Lithographie électronique : bâtonnets d'or ~100 nm dans disque de silice",
             tailles={"S": (1.0,), "M": (1.5,), "L": (3.0,)}),
}
TAILLE_TXT = {"NAG": "L{0} x D{1}", "CAG": "L{0} x D{1}, cage {6}", "FOU": "L{0} x D{1}, fourche {6}",
              "CUL": "{0} x {1} x {2}", "BRO": "L{0} x D{1}", "MIL": "L{0} x D{1}, aimant {4}x{5}",
              "ADN": "{0}", "OPT": "D{0}"}

# ------------------------------------------------------------------ usages
# (code, domaine, usage, architectures, fonctionnalisation, maturité)
MAT = {1: "Démontré en laboratoire", 2: "Recherche active", 3: "Concept à valider"}
USAGES = [
 ("FAB", "Fabrication", "Micro-assemblage de billes et puces de 10-200 µm", "FOU CUL", "Aucune", 1),
 ("FAB", "Fabrication", "Tri de micro-pièces défectueuses dans un canal", "FOU CUL", "Aucune", 1),
 ("FAB", "Fabrication", "Nettoyage de micro-canaux de puces microfluidiques", "BRO NAG", "Surface hydrophobe (silane)", 2),
 ("FAB", "Fabrication", "Dépôt de micro-gouttes de colle ou de résine", "CAG", "Cage chargée d'un gel", 3),
 ("FAB", "Fabrication", "Polissage local de micro-surfaces", "BRO", "Poils chargés d'abrasif", 3),
 ("FAB", "Fabrication", "Transport de micro-lentilles optiques", "FOU", "Aucune", 2),
 ("FAB", "Fabrication", "Mélange dans des micro-réacteurs", "NAG", "Aucune", 1),
 ("FAB", "Fabrication", "Assemblage de micro-ressorts et micro-engrenages (horlogerie)", "FOU", "Aucune", 2),
 ("FAB", "Fabrication", "Lubrification ponctuelle de micro-mécanismes", "CAG", "Cage chargée d'huile en gel", 3),
 ("ELE", "Électronique", "Placement de micro-LED", "FOU", "Aucune", 2),
 ("ELE", "Électronique", "Réparation de pistes par apport de particules conductrices", "CAG", "Particules d'argent dans la cage", 3),
 ("ELE", "Électronique", "Dépoussiérage de capteurs d'image", "BRO", "Poils antistatiques (revêtement conducteur)", 3),
 ("ELE", "Électronique", "Inspection de soudures de micro-composants", "CUL", "Marqueur fluorescent", 3),
 ("ENE", "Énergie", "Recherche de micro-fissures sur cellules solaires", "CUL", "Marqueur fluorescent", 3),
 ("ENE", "Énergie", "Brassage d'électrolyte dans des micro-batteries de test", "NAG", "Revêtement Ti inerte", 3),
 ("ENE", "Énergie", "Nettoyage de micro-pores de membranes de piles à combustible", "BRO", "Aucune", 3),
 ("ENV", "Environnement et eau", "Capture de microplastiques dans l'eau", "CAG BRO", "Surface hydrophobe", 2),
 ("ENV", "Environnement et eau", "Collecte de métaux lourds dissous", "NAG CAG", "Thiols sur or ou chitosane", 2),
 ("ENV", "Environnement et eau", "Dégradation de polluants par photocatalyse", "NAG", "Couche de TiO2 activée par UV", 1),
 ("ENV", "Environnement et eau", "Récupération de micro-gouttes d'huile", "BRO", "Surface oléophile", 2),
 ("ENV", "Environnement et eau", "Échantillonnage de bactéries dans l'eau", "CAG", "Anticorps de capture", 2),
 ("ENV", "Environnement et eau", "Surveillance d'aquarium et d'hydroponie", "MIL", "Aucune", 3),
 ("AGR", "Agriculture", "Apport de nutriments à des cultures végétales in vitro", "CAG", "Gel nutritif", 3),
 ("AGR", "Agriculture", "Inspection de racines en hydroponie", "MIL", "Aucune", 3),
 ("AGR", "Agriculture", "Tri de graines et de spores en laboratoire", "FOU", "Aucune", 3),
 ("AGR", "Agriculture", "Détection de pathogènes dans des échantillons de sol", "CAG", "Anticorps ou ADN de capture", 2),
 ("ALI", "Alimentation", "Détection de contaminants dans les liquides alimentaires", "NAG", "Récepteurs spécifiques + fluorescence", 2),
 ("ALI", "Alimentation", "Mélange d'émulsions en micro-volumes", "NAG", "Aucune", 2),
 ("ALI", "Alimentation", "Contrôle de fermentation (échantillonnage de levures)", "CAG", "Aucune", 3),
 ("SAN", "Santé (préclinique)", "Livraison ciblée de médicament sur modèle in vitro", "CAG ADN", "Médicament dans un hydrogel", 2),
 ("SAN", "Santé (préclinique)", "Transport de cellules pour l'ingénierie tissulaire", "CAG", "Surface adhésive pour cellules", 1),
 ("SAN", "Santé (préclinique)", "Débouchage de micro-caillots sur modèle", "NAG", "Revêtement Ti biocompatible", 2),
 ("SAN", "Santé (préclinique)", "Prélèvement de cellules isolées", "FOU", "Aucune", 2),
 ("SAN", "Santé (préclinique)", "Capture de cellules tumorales circulantes in vitro", "CAG", "Anticorps anti-EpCAM", 2),
 ("SAN", "Santé (préclinique)", "Hyperthermie magnétique ciblée sur culture", "NAG", "Particules d'oxyde de fer", 2),
 ("SAN", "Santé (préclinique)", "Nettoyage de canaux dentaires sur dent modèle", "BRO", "Aucune", 3),
 ("SAN", "Santé (préclinique)", "Livraison de médicament dans un modèle d'œil", "NAG", "Revêtement glissant (PEG)", 2),
 ("SAN", "Santé (préclinique)", "Ouverture conditionnelle d'une cage en présence d'une cible", "ADN", "Aptamères verrous", 1),
 ("PHA", "Pharmacie", "Criblage de médicaments avec agitation par puits", "NAG", "Aucune", 3),
 ("PHA", "Pharmacie", "Tests de dissolution contrôlée", "NAG", "Aucune", 3),
 ("REC", "Recherche et biologie", "Manipulation de cellules individuelles", "FOU OPT", "Aucune", 1),
 ("REC", "Recherche et biologie", "Mesure de viscosité locale", "NAG", "Aucune", 1),
 ("REC", "Recherche et biologie", "Étude du mucus et des biofilms", "NAG", "Aucune", 2),
 ("REC", "Recherche et biologie", "Modèle de nage bactérienne à bas Reynolds", "NAG MIL", "Aucune", 1),
 ("REC", "Recherche et biologie", "Positionnement de nanoparticules au nanomètre près", "ADN", "Brins de capture", 1),
 ("REC", "Recherche et biologie", "Piégeage de bactéries par la lumière", "OPT", "Aucune", 1),
 ("CHI", "Chimie", "Micro-agitateur pour gouttes et micro-puits", "NAG", "Aucune", 1),
 ("CHI", "Chimie", "Catalyse mobile en micro-réacteur", "NAG CAG", "Platine ou palladium", 2),
 ("MAT", "Matériaux et construction", "Réparation de micro-fissures par apport de résine", "CAG", "Résine de réparation encapsulée", 2),
 ("MAT", "Matériaux et construction", "Inspection de micro-porosités sur échantillons", "CUL", "Aucune", 3),
 ("TEX", "Textile", "Inspection et tri de fibres", "CUL FOU", "Aucune", 3),
 ("COS", "Cosmétique", "Test de pénétration de crèmes sur peau artificielle", "NAG", "Marqueur fluorescent", 3),
 ("OPQ", "Optique", "Nettoyage de connecteurs de fibre optique", "BRO", "Aucune", 3),
 ("MET", "Métrologie", "Cartographie de champ magnétique (le robot sert de sonde)", "CUL", "Aucune", 2),
 ("MET", "Métrologie", "Sonde de température locale", "NAG", "Marqueur thermosensible", 2),
 ("PAT", "Patrimoine", "Nettoyage de micro-cavités d'objets fragiles", "BRO MIL", "Poils souples (IP-PDMS)", 3),
 ("ESP", "Espace", "Manipulation d'échantillons en microgravité", "MIL FOU", "Aucune", 3),
 ("EDU", "Éducation", "Kit de démonstration de nage magnétique", "MIL", "Aucune", 1),
 ("EDU", "Éducation", "Course de robots magnétiques en classe", "MIL", "Aucune", 1),
 ("EDU", "Éducation", "Labyrinthe magnétique et initiation au pilotage", "MIL", "Aucune", 1),
 ("ART", "Art et design", "Micro-sculptures animées sous microscope", "NAG CUL", "Aucune", 3),
 ("ART", "Art et design", "Dessin par dépôt de pigments", "CAG", "Pigment en gel", 3),
]
# Plus petit détail de chaque architecture (même unité que la forme) et résolution minimale visée
def detail_min(arch, p):
    return {"NAG": lambda: p[2], "CAG": lambda: min(p[2], p[7]), "FOU": lambda: min(p[2], p[8]),
            "CUL": lambda: p[2], "BRO": lambda: p[4], "MIL": lambda: min(p[2], 0.7)}[arch]()
DETAIL_MIN_IMPRIMABLE = {"µm": 2.0, "mm": 0.5}   # 2 µm en deux photons 25x, 0,5 mm en résine de bureau
VOLUME_MAX = {"µm": (500.0, 500.0, 500.0), "mm": (50.0, 50.0, 60.0)}  # champ d'écriture / plateau

CHAMP_MAX_T = 0.010      # champ max du pilote de référence (bobines 30 mm, 1,5 A)
F_MAX_FIRMWARE = 60.0    # Hz

def evaluer(arch, p):
    """Point de fonctionnement simulé (voir scripts/simulation.py)."""
    vide = dict(liquide="", champ_mT="", frequence_utile_Hz="", decrochage_Hz="", vitesse_utile="", reynolds="")
    if arch in ("NAG", "CAG", "FOU", "MIL"):
        if arch == "MIL":
            liq, B = S.GLYCERINE, 0.005
            mod = S.modele_helice(p[0], p[1], p[2], p[3], p[4] + 1.6, 1.0, liquide=liq, unite=1e-3, aimant=(p[4], p[5]))
            fmax, u, k = 5.0, "mm/s", 1e3
        else:
            liq, B = S.EAU, CHAMP_MAX_T
            charge = {"CAG": lambda: p[6], "FOU": lambda: p[6] + 2 * p[8]}.get(arch, lambda: 0.0)()
            mod = S.modele_helice(*p[:6], liquide=liq, charge_d=charge)
            fmax, u, k = F_MAX_FIRMWARE, "µm/s", 1e6
        fd = S.frequence_decrochage(mod, B)
        fo = min(0.7 * fd, fmax)
        v = S.nager(mod, B, fo)
        return dict(liquide=liq.nom, champ_mT=B * 1e3, frequence_utile_Hz=round(fo, 1), decrochage_Hz=round(fd, 1),
                    vitesse_utile=f"{v * k:.3g} {u}", reynolds=float(f"{S.reynolds(v, mod.longueur, liq):.2g}"))
    if arch in ("CUL", "BRO"):
        per = 2 * (p[0] + p[2]) if arch == "CUL" else math.pi * (p[1] + 2 * p[3])
        v = S.vitesse_roulement(per * 1e-6, 5.0)
        return dict(vide, liquide="eau", champ_mT=CHAMP_MAX_T * 1e3, frequence_utile_Hz=5.0,
                    vitesse_utile=f"{v * 1e6:.3g} µm/s", reynolds=float(f"{S.reynolds(v, p[0] * 1e-6, S.EAU):.2g}"))
    return vide

SURETE_SANTE = "Labo uniquement ; tout usage sur le vivant exige un comité d'éthique et un cadre réglementaire"
SURETE = "Aucune énergie ni capacité de copie embarquée ; arrêt dès que le champ est coupé"

def construire():
    robots, compte = [], {}
    for code, dom, usage, archs, fonc, mat in USAGES:
        compte[code] = compte.get(code, 0) + 1
        num = compte[code]
        for a in archs.split():
            A = ARCH[a]
            for t, p in A["tailles"].items():
                r = dict(id=f"{code}-{num:02d}-{a}-{t}", domaine=dom, usage=usage, architecture=A["nom"],
                         taille=t, dimensions=TAILLE_TXT[a].format(*p) + " " + A["unite"],
                         fonctionnalisation=fonc, pilotage=A["pilotage"], fabrication=A["fabrication"],
                         maturite=MAT[mat], surete=SURETE_SANTE if code == "SAN" else SURETE,
                         imprimable=A["forme"] is not None, fichier="", version="v0.2")
                r.update(evaluer(a, p))
                if r["imprimable"]:
                    r["fichier"] = f"stl/{r['id']}.stl"
                robots.append((r, a, p))
    return robots

def ecrire_tableau(robots, chemin):
    doms = {}
    for x in robots: doms.setdefault(x["domaine"], []).append(x)
    ancre = lambda d: d.lower().replace(" ", "-").replace("(", "").replace(")", "")
    o = ["# Catalogue des robots (version 0.2)", "",
         f"{len(robots)} robots sur {len(doms)} domaines. Les performances sont simulées (scripts/simulation.py) "
         "au point de fonctionnement : 70 % de la fréquence de décrochage, plafonnée par le pilote. "
         "À recaler sur les premières mesures. Données complètes : `catalogue.json` et `catalogue.csv`.", "",
         "| Domaine | Robots |", "| --- | --- |"]
    o += [f"| [{d}](#{ancre(d)}) | {len(l)} |" for d, l in doms.items()]
    for d, l in doms.items():
        o += ["", f"## {d}", "", "| Identifiant | Usage | Architecture | Dimensions | Fonctionnalisation | Liquide | Fréquence (Hz) | Vitesse simulée | Maturité |",
              "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
        o += [f"| `{x['id']}` | {x['usage']} | {x['architecture']} | {x['dimensions']} | {x['fonctionnalisation']} | "
              f"{x['liquide']} | {x['frequence_utile_Hz']} | {x['vitesse_utile']} | {x['maturite']} |" for x in l]
    with open(chemin, "w", encoding="utf-8") as f:
        f.write("\n".join(o) + "\n")

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sortie", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "catalogue"))
    ap.add_argument("--stl", help="dossier où écrire un STL par robot imprimable")
    a = ap.parse_args()
    robots = construire()
    os.makedirs(a.sortie, exist_ok=True)
    lignes = [r for r, _, _ in robots]
    with open(os.path.join(a.sortie, "catalogue.json"), "w", encoding="utf-8") as f:
        json.dump(lignes, f, ensure_ascii=False, indent=1)
    with open(os.path.join(a.sortie, "catalogue.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(lignes[0]), delimiter=";"); w.writeheader(); w.writerows(lignes)
    ecrire_tableau(lignes, os.path.join(a.sortie, "README.md"))
    if a.stl:
        os.makedirs(a.stl, exist_ok=True)
        cache = {}
        for r, arch, p in robots:
            if not r["imprimable"]: continue
            cle = (arch, p)
            if cle not in cache: cache[cle] = ARCH[arch]["forme"](*p)
            F.ecrire_stl(os.path.join(a.stl, r["id"] + ".stl"), cache[cle], r["id"])
    imp = sum(r["imprimable"] for r in lignes)
    print(f"{len(lignes)} robots, {len(USAGES)} usages, {len({r['domaine'] for r in lignes})} domaines, {imp} imprimables")

if __name__ == "__main__":
    main()
