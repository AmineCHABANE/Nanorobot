"""Génère l'annuaire européen de la micro- et nanorobotique (pages FR et EN).

Données : docs/annuaire-europe.json. Chaque entrée a une source publique ouverte
et vérifiée à la date indiquée. Lancer : python scripts/annuaire_europe.py
"""
import html
import json
from pathlib import Path

DOCS = Path(__file__).resolve().parent.parent / "docs"
BASE = "https://aminechabane.github.io/Nanorobot/"
CONTACT = "chabane.amine7@icloud.com"

TXT = {
    "fr": {
        "fichier": "annuaire-europeen-microrobotique.html",
        "titre": "Annuaire européen de la micro- et nanorobotique : laboratoires, projets, entreprises",
        "desc": "Les laboratoires, projets financés par l'UE, entreprises, conférences et cours de micro- et nanorobotique en Europe, chacun avec sa source. Mis à jour régulièrement.",
        "h1": "Annuaire européen de la micro- et nanorobotique",
        "intro": "Qui fait quoi en Europe : laboratoires, projets financés par l'Union européenne, entreprises, conférences et cours. Chaque fiche renvoie à une source publique, vérifiée à la date indiquée. Nanorobot n'a aucun lien avec les acteurs cités.",
        "cats": {"labo": "Laboratoires", "projet": "Projets financés par l'UE", "entreprise": "Entreprises", "evenement": "Conférences", "reseau": "Réseaux", "formation": "Cours en ligne"},
        "cols": ["Nom", "Pays", "Ce qu'on y fait", "Technologies", "Source"],
        "src": "source",
        "maj": "Vérifié le", "fiches": "fiches",
        "corriger": f"Une fiche à corriger ou à ajouter ? Écrivez à <a href=\"mailto:{CONTACT}\">{CONTACT}</a> avec un lien vers une source publique.",
        "autre": ("In English", "en/european-microrobotics-directory.html"),
        "nav": ["Guides", "TP gratuit"], "navl": ["./#kits", "tp-gratuit.html"],
        "pied": '<a href="./">Boutique</a><a href="cgv.html">CGV et mentions légales</a>',
        "locale": "fr_FR",
        "accueil": "Nanorobot",
    },
    "en": {
        "fichier": "en/european-microrobotics-directory.html",
        "titre": "European micro- and nanorobotics directory: labs, EU projects, companies",
        "desc": "Labs, EU-funded projects, companies, conferences and courses in micro- and nanorobotics across Europe, each with its source. Updated regularly.",
        "h1": "European micro- and nanorobotics directory",
        "intro": "Who does what in Europe: labs, EU-funded projects, companies, conferences and courses. Every entry links to a public source, checked on the date shown. Nanorobot has no ties with the organisations listed.",
        "cats": {"labo": "Labs", "projet": "EU-funded projects", "entreprise": "Companies", "evenement": "Conferences", "reseau": "Networks", "formation": "Online courses"},
        "cols": ["Name", "Country", "Focus", "Technologies", "Source"],
        "src": "source",
        "maj": "Checked on", "fiches": "entries",
        "corriger": f"An entry to fix or add? Write to <a href=\"mailto:{CONTACT}\">{CONTACT}</a> with a link to a public source.",
        "autre": ("En français", "../annuaire-europeen-microrobotique.html"),
        "nav": ["Guides", "Free lab"], "navl": ["./#offers", "free-lab.html"],
        "pied": '<a href="./">Home</a><a href="../cgv.html" hreflang="fr">Terms of sale (French)</a>',
        "locale": "en_GB",
        "accueil": "Nanorobot",
    },
}


def technos(x, pre):
    """Étiquettes de technologies, liées à l'atlas (docs/technologies.html ou docs/en/technologies.html) dès qu'il existe."""
    atlas = DOCS / ("en" if pre else "") / "technologies.html"
    noms = [(tid, html.escape(tid.replace("-", " "))) for tid in x.get("technos", [])]
    if atlas.exists():
        return ", ".join(f'<a href="technologies.html#{tid}">{nom}</a>' for tid, nom in noms)
    return ", ".join(nom for _, nom in noms)


def page(lang, donnees):
    t = TXT[lang]
    e = html.escape
    url = BASE + t["fichier"]
    pre = "../" if "/" in t["fichier"] else ""
    fr_url = BASE + TXT["fr"]["fichier"]
    en_url = BASE + TXT["en"]["fichier"]
    sections = []
    for cat, nom_cat in t["cats"].items():
        lignes = [x for x in donnees["entrees"] if x["type"] == cat]
        if not lignes:
            continue
        rangs = "".join(
            f"<tr><td><b>{e(x.get('nom_' + lang, x['nom']))}</b><br><span class=\"soft\">{e(x.get('lieu_' + lang, x['lieu']))}</span></td><td>{e(x['pays'][lang])}</td>"
            f"<td>{e(x['quoi'][lang])}</td><td class=\"soft\">{technos(x, pre)}</td><td><a href=\"{e(x['source'])}\" rel=\"noopener\">{t['src']}</a></td></tr>"
            for x in sorted(lignes, key=lambda x: (x["pays"][lang], x["nom"]))
        )
        sections.append(
            f"<h2 id=\"{cat}\">{nom_cat} ({len(lignes)})</h2>\n<table><thead><tr>"
            + "".join(f"<th>{c}</th>" for c in t["cols"])
            + f"</tr></thead><tbody>{rangs}</tbody></table>"
        )
    ld_list = {
        "@context": "https://schema.org", "@type": "ItemList", "name": t["h1"], "inLanguage": lang,
        "numberOfItems": len(donnees["entrees"]),
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": x.get("nom_" + lang, x["nom"]), "url": x["source"]}
            for i, x in enumerate(donnees["entrees"])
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
<meta name="description" content="{e(t['desc'])}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="fr" href="{fr_url}">
<link rel="alternate" hreflang="en" href="{en_url}">
<link rel="alternate" hreflang="x-default" href="{en_url}">
<link rel="icon" href="{pre}favicon.svg" type="image/svg+xml">
<meta property="og:type" content="article">
<meta property="og:locale" content="{t['locale']}">
<meta property="og:site_name" content="Nanorobot">
<meta property="og:title" content="{e(t['titre'])}">
<meta property="og:description" content="{e(t['desc'])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}images/og.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&family=Inter:wght@400;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{pre}site.css">
<script type="application/ld+json">{json.dumps(ld_bc, ensure_ascii=False)}</script>
<script type="application/ld+json">{json.dumps(ld_list, ensure_ascii=False)}</script>
</head>
<body>
<header>
<nav><b><a href="./" style="text-decoration:none">Nanorobot</a></b><span><a href="{t['navl'][0]}">{t['nav'][0]}</a><a href="{t['navl'][1]}">{t['nav'][1]}</a><a href="{t['autre'][1]}" hreflang="{'en' if lang == 'fr' else 'fr'}">{t['autre'][0]}</a><a href="https://github.com/AmineCHABANE/Nanorobot">GitHub</a></span></nav>
<div class="in"><h1>{e(t['h1'])}</h1><p>{e(t['intro'])}</p></div>
</header>
<main>
<p class="soft">{t['maj']} {donnees['verifie_le']} · {len(donnees['entrees'])} {t['fiches']} · <a href="#labo">{t['cats']['labo']}</a> · <a href="#projet">{t['cats']['projet']}</a> · <a href="#entreprise">{t['cats']['entreprise']}</a></p>
{chr(10).join(sections)}
<p>{t['corriger']}</p>
</main>
<footer><div class="in"><span>Nanorobot · contenus numériques · plans libres CERN-OHL-S et logiciel MIT · TVA non applicable, art. 293 B du CGI</span><span>{t['pied']}</span></div></footer>
</body>
</html>
"""


def main():
    donnees = json.loads((DOCS / "annuaire-europe.json").read_text(encoding="utf-8"))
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
