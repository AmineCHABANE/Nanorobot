"""Contrôle qualité de la boutique (docs/) : liens, paiements, référencement, mentions."""
import json
import re
from pathlib import Path

import pytest

DOCS = Path(__file__).resolve().parent.parent / "docs"
PAGES = sorted(DOCS.glob("*.html")) + sorted(DOCS.glob("en/*.html"))
STRIPE = re.compile(r"https://buy\.stripe\.com/[A-Za-z0-9]+")


def _texte(p):
    return p.read_text(encoding="utf-8")


@pytest.mark.parametrize("page", PAGES, ids=lambda p: p.relative_to(DOCS).as_posix())
def test_liens_internes_existent(page):
    for lien in re.findall(r'(?:href|src)="([^"]+)"', _texte(page)):
        if lien.startswith(("http", "mailto:", "#", "data:", "javascript")) or "${" in lien:
            continue
        cible = lien.split("#")[0].split("?")[0]
        if cible:
            assert (page.parent / cible).exists(), f"{page.name} : lien cassé {lien}"


@pytest.mark.parametrize("page", PAGES, ids=lambda p: p.relative_to(DOCS).as_posix())
def test_titre_description_et_json_ld(page):
    s = _texte(page)
    assert re.search(r"<title>[^<]{10,}</title>", s), page.name
    assert 'name="description"' in s, page.name
    for bloc in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
        json.loads(bloc)


def test_sitemap_couvre_toutes_les_pages():
    plan = _texte(DOCS / "sitemap.xml")
    absentes = [p.relative_to(DOCS).as_posix() for p in PAGES
                if p.name != "index.html" and p.relative_to(DOCS).as_posix() not in plan]
    assert not absentes, absentes


def test_offres_coherentes_avec_le_json_ld():
    s = _texte(DOCS / "index.html")
    offres = re.findall(r'\{n:"[^"]+",p:"(\d+) €".*?u:"([^"]+)"', s)
    assert len(offres) >= 6
    produits = next(json.loads(b) for b in re.findall(
        r'<script type="application/ld\+json">(.*?)</script>', s, re.S) if '"ItemList"' in b)
    ld = {e["item"]["offers"]["url"]: e["item"]["offers"]["price"] for e in produits["itemListElement"]}
    for prix, url in offres:
        assert ld.get(url) == prix, f"prix ou lien différent pour {url}"
    # Repli sans JavaScript : chaque lien de paiement est aussi en HTML statique.
    statique = s.split("<noscript>", 1)[1].split("</noscript>", 1)[0]
    for _, url in offres:
        assert url in statique


def test_liens_de_paiement_connus():
    connus = set(STRIPE.findall(_texte(DOCS / "index.html")))
    for p in PAGES:
        for url in STRIPE.findall(_texte(p)):
            assert url in connus, f"{p.name} : lien Stripe inconnu de la boutique {url}"


def test_mentions_obligatoires():
    cgv = _texte(DOCS / "cgv.html")
    assert "293 B" in cgv
    assert "L221-28" in cgv
    assert "Hébergeur" in cgv
    assert "plateforme européenne de règlement en ligne des litiges a fermé" in cgv


def test_contact_email_publie():
    for page in ("cgv.html", "index.html", "etablissements.html"):
        assert "chabane.amine7@icloud.com" in _texte(DOCS / page), page


def test_annuaire_europeen():
    donnees = json.loads(_texte(DOCS / "annuaire-europe.json"))
    assert len(donnees["entrees"]) >= 20
    for x in donnees["entrees"]:
        assert x["source"].startswith("https://"), x["nom"]
        assert x["pays"]["fr"] and x["pays"]["en"] and x["quoi"]["fr"] and x["quoi"]["en"], x["nom"]
    for page in ("annuaire-europeen-microrobotique.html", "en/european-microrobotics-directory.html"):
        s = _texte(DOCS / page)
        assert 'hreflang="fr"' in s and 'hreflang="en"' in s
        for x in donnees["entrees"]:
            assert x["source"].replace("&", "&amp;") in s or x["source"] in s, (page, x["nom"])


def test_versions_anglaises_liees():
    """Chaque page anglaise pointe vers sa version française (hreflang) et réciproquement."""
    for p in sorted(DOCS.glob("en/*.html")):
        s = _texte(p)
        assert 'hreflang="fr"' in s and 'hreflang="en"' in s, p.name
        fr = s.split('hreflang="fr" href="https://aminechabane.github.io/Nanorobot/', 1)[1].split('"', 1)[0] or "index.html"
        assert 'hreflang="en"' in _texte(DOCS / fr), fr


def test_veille_europeenne():
    donnees = json.loads(_texte(DOCS / "veille.json"))
    for n in donnees["numeros"]:
        assert n["breves"], n["id"]
        for b in n["breves"]:
            assert b["source"].startswith("https://") and b["fr"] and b["en"], b["source"]
    for page in ("veille-microrobotique.html", "en/microrobotics-watch.html"):
        s = _texte(DOCS / page)
        assert 'hreflang="fr"' in s and 'hreflang="en"' in s
        for n in donnees["numeros"]:
            for b in n["breves"]:
                assert b["source"] in s, (page, b["source"])
