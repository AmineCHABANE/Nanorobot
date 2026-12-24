"""Génère l'atlas des technologies des micro- et nanorobots (pages FR et EN).

Données : docs/technologies.json (fiches sourcées). Chaque fiche dit à quoi sert
la technologie, son échelle, sa maturité, ses limites, ses sources, le code du dépôt
qui s'en sert et, quand il existe, le produit ou TP Nanorobot pour la pratiquer.
Lancer : python scripts/atlas_technologies.py
"""
import html
import json
from pathlib import Path

DOCS = Path(__file__).resolve().parent.parent / "docs"
BASE = "https://aminechabane.github.io/Nanorobot/"
DEPOT = "https://github.com/AmineCHABANE/Nanorobot/blob/main/"
CONTACT = "chabane.amine7@icloud.com"

# Passage à la pratique : technologie -> (page gratuite FR, page gratuite EN, offre).
# Les offres renvoient à la boutique (jamais directement à un lien de paiement).
PRATIQUE = {
    "impression-resine-msla": ("microrobot-magnetique-diy.html", "build-magnetic-microrobot.html", "guide"),
    "actionnement-magnetique": ("microrobot-magnetique-diy.html", "build-magnetic-microrobot.html", "guide"),
    "gradient-magnetique": ("bobines-helmholtz-esp32.html", "helmholtz-coil-calculator.html", "guide"),
    "aimants-ndfeb": ("tp-gratuit.html", "free-lab.html", "pack"),
    "materiaux-magnetiques-doux": ("tp-corrosion-fer-oxydoreduction.html", None, "pack"),
    "materiaux-biodegradables": (None, None, "tp2"),
    "bobines-helmholtz-maxwell": ("bobines-helmholtz-esp32.html", "helmholtz-coil-calculator.html", "guide"),
    "suivi-video": ("capteur-effet-hall-esp32.html", None, "guide"),
    "commande-essaims": ("essaim-microrobots-un-seul-champ.html", "swarm-one-magnetic-field.html", "tp2"),
    "commande-boucle-fermee": ("projet-esp32-lycee-si.html", None, "guide"),
    "simulation-bas-reynolds": ("nombre-de-reynolds-microrobot.html", "reynolds-number-calculator.html", "pack"),
    "propulsion-chimique": (None, None, "tp3"),
    "actionnement-acoustique": (None, None, "tp3"),
    "hydrogels-stimulables": (None, None, "tp3"),
    "actionnement-optique": (None, None, "tp3"),
    "surveillance-champ": ("capteur-effet-hall-esp32.html", None, "guide"),
}

TXT = {
    "fr": {
        "fichier": "technologies.html",
        "titre": "Atlas des technologies des micro- et nanorobots : fabrication, actionnement, matériaux, commande",
        "desc": "{n} technologies des micro- et nanorobots expliquées simplement : principe, échelle, maturité, limites, sources scientifiques, code libre et TP pour passer à la pratique.",
        "h1": "Atlas des technologies des micro- et nanorobots",
        "intro": "Toutes les briques d'un micro- ou nanorobot sur une page : comment on le fabrique, comment on le fait bouger, en quoi il est fait et comment on le pilote. Chaque fiche cite ses sources et dit ce que vous pouvez en faire vous-même, avec nos plans libres et nos TP.",
        "cats": {"fabrication": "Fabrication", "actionnement": "Actionnement", "materiaux": "Matériaux", "commande": "Commande et mesure"},
        "mat": {"commercial": "dans le commerce", "labo": "en laboratoire", "preclinique": "préclinique"},
        "echelle": "Échelle", "maturite": "Maturité", "plus": "Atouts", "moins": "Limites",
        "sources": "Sources", "code": "Code libre du dépôt", "faire": "Passer à la pratique",
        "gratuit": "page gratuite",
        "offres": {
            "guide": "Guide « Construire son labo de microrobots magnétiques » (12 €)",
            "pack": "Pack enseignant : 6 TP du lycée à la licence (19 €)",
            "tp2": "Pack TP n° 2 : essaim et nageur biodégradable (15 €)",
            "tp3": "Pack TP n° 3 : au-delà du magnétisme (15 €)",
        },
        "boutique": "./#offres",
        "maj": "Vérifié le", "fiches": "technologies",
        "cta": "Enseignant, formateur ou labo ? Les guides et TP Nanorobot transforment ces technologies en séances clé en main, avec du matériel à moins de 100 €.",
        "ctab": "Voir les guides et TP",
        "corriger": f"Une fiche à corriger ou une technologie à ajouter ? Écrivez à <a href=\"mailto:{CONTACT}\">{CONTACT}</a> avec une source publique.",
        "autre": ("In English", "en/technologies.html"),
        "annuaire": ("Annuaire européen", "annuaire-europeen-microrobotique.html"),
        "nav": ["Guides", "TP gratuit"], "navl": ["./#kits", "tp-gratuit.html"],
        "pied": '<a href="./">Boutique</a><a href="cgv.html">CGV et mentions légales</a>',
        "locale": "fr_FR",
    },
    "en": {
        "fichier": "en/technologies.html",
        "titre": "Atlas of micro- and nanorobot technologies: fabrication, actuation, materials, control",
        "desc": "{n} micro- and nanorobot technologies explained plainly: principle, scale, maturity, limits, scientific sources, open code and labs to try them yourself.",
        "h1": "Atlas of micro- and nanorobot technologies",
        "intro": "Every building block of a micro- or nanorobot on one page: how it is made, how it moves, what it is made of and how it is steered. Each entry cites its sources and says what you can do with it yourself, using our open plans and labs.",
        "cats": {"fabrication": "Fabrication", "actionnement": "Actuation", "materiaux": "Materials", "commande": "Control and sensing"},
        "mat": {"commercial": "commercial", "labo": "lab stage", "preclinique": "preclinical"},
        "echelle": "Scale", "maturite": "Maturity", "plus": "Strengths", "moins": "Limits",
        "sources": "Sources", "code": "Open code in the repository", "faire": "Try it",
        "gratuit": "free page",
        "offres": {
            "guide": "Guide “Build your own magnetic microrobot lab” (€12, in French)",
            "pack": "Teacher pack: 6 labs, high school to undergraduate (€19, in French)",
            "tp2": "Lab pack no. 2: swarm and biodegradable swimmer (€15, in French)",
            "tp3": "Lab pack no. 3: beyond magnetism (€15, in French)",
        },
        "boutique": "./#offers",
        "maj": "Checked on", "fiches": "technologies",
        "cta": "Teacher, trainer or lab? Nanorobot guides and labs turn these technologies into ready-to-run sessions with under €100 of equipment.",
        "ctab": "See guides and labs",
        "corriger": f"An entry to fix or a technology to add? Write to <a href=\"mailto:{CONTACT}\">{CONTACT}</a> with a public source.",
        "autre": ("En français", "../technologies.html"),
        "annuaire": ("European directory", "european-microrobotics-directory.html"),
        "nav": ["Guides", "Free lab"], "navl": ["./#offers", "free-lab.html"],
        "pied": '<a href="./">Home</a><a href="../cgv.html" hreflang="fr">Terms of sale (French)</a>',
        "locale": "en_GB",
    },
}


def fiche(x, lang, t, pre):
    e = html.escape
    sources = " ".join(f'<a href="{e(s)}" rel="noopener">[{i + 1}]</a>' for i, s in enumerate(x["sources"]))
    lignes = [
        f"<p>{e(x['principe'][lang])}</p>",
        f"<p class=\"soft\">{t['echelle']} : {e(x['echelle'])} · {t['maturite']} : {t['mat'][x['maturite']]}</p>",
        f"<p><b>{t['plus']}</b> : {e(x['plus'][lang])}<br><b>{t['moins']}</b> : {e(x['moins'][lang])}</p>",
        f"<p class=\"soft\">{t['sources']} : {sources}"
        + (f" · {t['code']} : <a href=\"{DEPOT}{e(x['depot'])}\">{e(x['depot'])}</a>" if x["depot"] else "")
        + "</p>",
    ]
    if x["id"] in PRATIQUE:
        fr, en, offre = PRATIQUE[x["id"]]
        gratuit = fr if lang == "fr" else en
        morceaux = []
        if gratuit and (DOCS / ("en/" if pre else "") / gratuit).exists():
            morceaux.append(f'<a href="{gratuit}">{t["gratuit"]}</a>')
        morceaux.append(f'<a href="{t["boutique"]}">{e(t["offres"][offre])}</a>')
        lignes.append(f"<p>➜ <b>{t['faire']}</b> : {' · '.join(morceaux)}</p>")
    return f'<article class="card" id="{x["id"]}"><h3>{e(x["nom"][lang])}</h3>{"".join(lignes)}</article>'


def page(lang, donnees):
    t = TXT[lang]
    e = html.escape
    url = BASE + t["fichier"]
    pre = "../" if "/" in t["fichier"] else ""
    fr_url, en_url = BASE + TXT["fr"]["fichier"], BASE + TXT["en"]["fichier"]
    sections, sommaire = [], []
    for cat, nom_cat in t["cats"].items():
        lot = [x for x in donnees["entrees"] if x["cat"] == cat]
        sommaire.append(f'<a href="#{cat}">{nom_cat} ({len(lot)})</a>')
        sections.append(f'<h2 id="{cat}">{nom_cat}</h2>\n' + "\n".join(fiche(x, lang, t, pre) for x in lot))
    annuaire = ""
    if (DOCS / ("en/" if pre else "") / t["annuaire"][1]).exists():
        annuaire = f'<a href="{t["annuaire"][1]}">{t["annuaire"][0]}</a>'
    ld_terms = {
        "@context": "https://schema.org", "@type": "DefinedTermSet", "name": t["h1"], "inLanguage": lang, "url": url,
        "hasDefinedTerm": [
            {"@type": "DefinedTerm", "@id": f"{url}#{x['id']}", "name": x["nom"][lang], "description": x["principe"][lang],
             "url": f"{url}#{x['id']}"} for x in donnees["entrees"]
        ],
    }
    ld_bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Nanorobot", "item": BASE},
        {"@type": "ListItem", "position": 2, "name": t["h1"], "item": url}]}
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(t['titre'])} | Nanorobot</title>
<meta name="description" content="{e(t['desc'].format(n=len(donnees['entrees'])))}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="fr" href="{fr_url}">
<link rel="alternate" hreflang="en" href="{en_url}">
<link rel="alternate" hreflang="x-default" href="{en_url}">
<link rel="icon" href="{pre}favicon.svg" type="image/svg+xml">
<meta property="og:type" content="article">
<meta property="og:locale" content="{t['locale']}">
<meta property="og:site_name" content="Nanorobot">
<meta property="og:title" content="{e(t['titre'])}">
<meta property="og:description" content="{e(t['desc'].format(n=len(donnees['entrees'])))}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}images/og.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&family=Inter:wght@400;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{pre}site.css">
<style>.card{{border:1px solid #ddd;border-radius:10px;padding:1rem 1.2rem;margin:1rem 0}}.card h3{{margin-top:0}}</style>
<script type="application/ld+json">{json.dumps(ld_bc, ensure_ascii=False)}</script>
<script type="application/ld+json">{json.dumps(ld_terms, ensure_ascii=False)}</script>
</head>
<body>
<header>
<nav><b><a href="./" style="text-decoration:none">Nanorobot</a></b><span><a href="{t['navl'][0]}">{t['nav'][0]}</a><a href="{t['navl'][1]}">{t['nav'][1]}</a>{annuaire}<a href="{t['autre'][1]}" hreflang="{'en' if lang == 'fr' else 'fr'}">{t['autre'][0]}</a><a href="https://github.com/AmineCHABANE/Nanorobot">GitHub</a></span></nav>
<div class="in"><h1>{e(t['h1'])}</h1><p>{e(t['intro'])}</p></div>
</header>
<main>
<p class="soft">{t['maj']} {donnees['verifie_le']} · {len(donnees['entrees'])} {t['fiches']} · {' · '.join(sommaire)}</p>
{chr(10).join(sections)}
<p class="card"><b>{e(t['cta'])}</b><br><a href="{t['boutique']}">{t['ctab']} →</a></p>
<p>{t['corriger']}</p>
</main>
<footer><div class="in"><span>Nanorobot · contenus numériques · plans libres CERN-OHL-S et logiciel MIT · TVA non applicable, art. 293 B du CGI</span><span>{t['pied']}</span></div></footer>
</body>
</html>
"""


def main():
    donnees = json.loads((DOCS / "technologies.json").read_text(encoding="utf-8"))
    for lang in TXT:
        (DOCS / TXT[lang]["fichier"]).write_text(page(lang, donnees), encoding="utf-8")
    plan = (DOCS / "sitemap.xml").read_text(encoding="utf-8")
    for lang in TXT:
        loc = BASE + TXT[lang]["fichier"]
        if loc not in plan:
            plan = plan.replace("</urlset>", f"<url><loc>{loc}</loc><lastmod>{donnees['verifie_le']}</lastmod></url>\n</urlset>")
    (DOCS / "sitemap.xml").write_text(plan, encoding="utf-8")


if __name__ == "__main__":
    main()
