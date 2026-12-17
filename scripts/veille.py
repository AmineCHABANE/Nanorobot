"""Génère la veille européenne de la microrobotique (FR : docs/veille-microrobotique.html,
EN : docs/en/microrobotics-watch.html) depuis docs/veille.json.

Chaque brève renvoie à sa source ouverte et vérifiée. Lancer : python scripts/veille.py
"""
import html
import json
from pathlib import Path

DOCS = Path(__file__).resolve().parent.parent / "docs"
BASE = "https://aminechabane.github.io/Nanorobot/"
CONTACT = "chabane.amine7@icloud.com"
FICHIERS = {"fr": "veille-microrobotique.html", "en": "en/microrobotics-watch.html"}
MOIS = {"fr": "janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split(),
        "en": "January February March April May June July August September October November December".split()}
T = {
    "fr": {"h1": "Veille européenne de la microrobotique", "desc": "Chaque mois, les avancées européennes en micro- et nanorobotique : résultats de laboratoire, projets financés, entreprises. Brèves courtes et sourcées.",
           "intro": "Les avancées européennes en micro- et nanorobotique, résumées en quelques lignes, chacune liée à sa source. Pour les acteurs, voir l'annuaire européen.",
           "annuaire": ("Annuaire européen", "annuaire-europeen-microrobotique.html"), "autre": ("In English", "en/microrobotics-watch.html"),
           "src": "source", "tech": "Technologies", "ecrire": f"Une avancée européenne à signaler ? Écrivez à <a href=\"mailto:{CONTACT}\">{CONTACT}</a> avec le lien vers la publication.",
           "nav": '<a href="./#kits">Guides</a><a href="tp-gratuit.html">TP gratuit</a>', "pied": '<a href="./">Boutique</a><a href="cgv.html">CGV et mentions légales</a>',
           "pied_txt": "Nanorobot · contenus numériques · plans libres CERN-OHL-S et logiciel MIT · TVA non applicable, art. 293 B du CGI", "locale": "fr_FR"},
    "en": {"h1": "European microrobotics watch", "desc": "Every month, European advances in micro- and nanorobotics: lab results, funded projects, companies. Short, sourced news items.",
           "intro": "European advances in micro- and nanorobotics, summed up in a few lines, each linked to its source. For the organisations involved, see the European directory.",
           "annuaire": ("European directory", "european-microrobotics-directory.html"), "autre": ("En français", "../veille-microrobotique.html"),
           "src": "source", "tech": "Technologies", "ecrire": f"A European advance worth reporting? Write to <a href=\"mailto:{CONTACT}\">{CONTACT}</a> with a link to the publication.",
           "nav": '<a href="./#offers">Guides</a><a href="free-lab.html">Free lab</a>', "pied": '<a href="./">Home</a><a href="../cgv.html" hreflang="fr">Terms of sale (French)</a>',
           "pied_txt": "Nanorobot · digital content · open hardware CERN-OHL-S and MIT software · VAT not applicable (art. 293 B CGI)", "locale": "en_GB"},
}


def date_lisible(d, lang):
    morceaux = d.split("-")
    if len(morceaux) == 1:
        return morceaux[0]
    a, m = morceaux[0], MOIS[lang][int(morceaux[1]) - 1]
    if len(morceaux) == 3:
        j = int(morceaux[2])
        return (f"{'1er' if j == 1 else j} {m} {a}") if lang == "fr" else f"{m} {j}, {a}"
    return f"{m} {a}"


def technos(ids, pre):
    atlas = DOCS / ("en" if pre else "") / "technologies.html"
    noms = [(i, html.escape(i.replace("-", " "))) for i in ids]
    if atlas.exists():
        return ", ".join(f'<a href="technologies.html#{i}">{n}</a>' for i, n in noms)
    return ", ".join(n for _, n in noms)


def page(lang, donnees):
    t, e = T[lang], html.escape
    fichier = FICHIERS[lang]
    pre = "../" if "/" in fichier else ""
    url = BASE + fichier
    corps, articles = [], []
    for n in donnees["numeros"]:
        breves = sorted(n["breves"], key=lambda b: b["date"], reverse=True)
        items = "".join(
            f"<li><p><b>{e(date_lisible(b['date'], lang))} · {e(b['qui'] if lang == 'fr' else b['qui_en'])}</b><br>{e(b[lang])}"
            f" <a href=\"{e(b['source'])}\" rel=\"noopener\">{t['src']}</a></p>"
            f"<p class=\"soft\">{t['tech']} : {technos(b['technos'], pre)}</p></li>" for b in breves)
        corps.append(f"<h2 id=\"{n['id']}\">{e(n['titre'][lang])}</h2>\n<p>{e(n['chapo'][lang])}</p>\n<ul>{items}</ul>")
        articles.append({"@type": "Article", "headline": n["titre"][lang], "datePublished": n["date"], "inLanguage": lang,
                         "url": f"{url}#{n['id']}", "author": {"@type": "Organization", "name": "Nanorobot"}})
    ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": t["h1"], "inLanguage": lang, "url": url, "hasPart": articles}
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(t['h1'])} | Nanorobot</title>
<meta name="description" content="{e(t['desc'])}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="fr" href="{BASE}{FICHIERS['fr']}">
<link rel="alternate" hreflang="en" href="{BASE}{FICHIERS['en']}">
<link rel="alternate" hreflang="x-default" href="{BASE}{FICHIERS['en']}">
<link rel="icon" href="{pre}favicon.svg" type="image/svg+xml">
<meta property="og:type" content="article">
<meta property="og:locale" content="{t['locale']}">
<meta property="og:site_name" content="Nanorobot">
<meta property="og:title" content="{e(t['h1'])}">
<meta property="og:description" content="{e(t['desc'])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}images/og.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&family=Inter:wght@400;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{pre}site.css">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
<header>
<nav><b><a href="./" style="text-decoration:none">Nanorobot</a></b><span>{t['nav']}<a href="{t['annuaire'][1]}">{t['annuaire'][0]}</a><a href="{t['autre'][1]}" hreflang="{'en' if lang == 'fr' else 'fr'}">{t['autre'][0]}</a></span></nav>
<div class="in"><h1>{e(t['h1'])}</h1><p>{e(t['intro'])}</p></div>
</header>
<main>
{chr(10).join(corps)}
<p>{t['ecrire']}</p>
</main>
<footer><div class="in"><span>{t['pied_txt']}</span><span>{t['pied']}</span></div></footer>
</body>
</html>
"""


def main():
    donnees = json.loads((DOCS / "veille.json").read_text(encoding="utf-8"))
    for lang, fichier in FICHIERS.items():
        (DOCS / fichier).write_text(page(lang, donnees), encoding="utf-8")
    plan = (DOCS / "sitemap.xml").read_text(encoding="utf-8")
    derniere = max(n["date"] for n in donnees["numeros"])
    for fichier in FICHIERS.values():
        loc = BASE + fichier
        if loc not in plan:
            plan = plan.replace("</urlset>", f"<url><loc>{loc}</loc><lastmod>{derniere}</lastmod></url>\n</urlset>")
    (DOCS / "sitemap.xml").write_text(plan, encoding="utf-8")


if __name__ == "__main__":
    main()
