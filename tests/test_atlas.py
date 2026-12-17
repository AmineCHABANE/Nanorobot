"""Atlas des technologies (docs/technologies.json et pages), firmware de lévitation, format de mesure."""
import json
import re
import subprocess
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
DOCS = RACINE / "docs"
ATLAS = json.loads((DOCS / "technologies.json").read_text(encoding="utf-8"))
CATS = {"fabrication", "actionnement", "materiaux", "commande"}


def test_schema_et_ids_uniques():
    ids = [x["id"] for x in ATLAS["entrees"]]
    assert len(ids) == len(set(ids)) >= 24
    for x in ATLAS["entrees"]:
        assert re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", x["id"])
        assert x["cat"] in CATS and x["maturite"] in {"commercial", "labo", "preclinique"}
        for champ in ("nom", "principe", "plus", "moins"):
            assert x[champ]["fr"].strip() and x[champ]["en"].strip(), (x["id"], champ)
        assert x["sources"] and all(s.startswith("https://") for s in x["sources"]), x["id"]
        if x["depot"]:
            assert (RACINE / x["depot"]).exists(), x["depot"]
    assert {x["cat"] for x in ATLAS["entrees"]} == CATS


def test_pages_a_jour():
    """Les pages committées sont celles que produit le générateur (pas d'édition à la main)."""
    avant = {p: (DOCS / p).read_text(encoding="utf-8") for p in ("technologies.html", "en/technologies.html")}
    subprocess.run([sys.executable, str(RACINE / "scripts" / "atlas_technologies.py")], check=True)
    for p, s in avant.items():
        assert (DOCS / p).read_text(encoding="utf-8") == s, f"{p} : relancer scripts/atlas_technologies.py"
    for x in ATLAS["entrees"]:
        assert f'id="{x["id"]}"' in avant["technologies.html"]
        assert f'id="{x["id"]}"' in avant["en/technologies.html"]


def test_chaque_fiche_pratique_mene_a_une_offre():
    sys.path.insert(0, str(RACINE / "scripts"))
    from atlas_technologies import PRATIQUE
    ids = {x["id"] for x in ATLAS["entrees"]}
    assert set(PRATIQUE) <= ids
    assert len(PRATIQUE) >= 12
    s = (DOCS / "technologies.html").read_text(encoding="utf-8")
    assert s.count("Passer à la pratique") == len(PRATIQUE)


def test_firmware_levitation_sur():
    s = (RACINE / "controle" / "levitation_acoustique" / "levitation_acoustique.ino").read_text(encoding="utf-8")
    assert "DUREE_MAX_MS" in s and "F_MIN" in s and "F_MAX" in s
    assert "ligne.length() < 64" in s


def test_exemple_de_mesure_analysable():
    sys.path[:0] = [str(RACINE / "appli"), str(RACINE / "controle" / "pilote_auto"), str(RACINE / "scripts")]
    import nanorobot
    fichier = RACINE / "mesures" / "exemple-FAB-03-NAG-M.csv"
    assert "SYNTHÉTIQUE" in fichier.read_text(encoding="utf-8").splitlines()[0]
    r = nanorobot.caracteriser_csv(str(fichier), "FAB-03-NAG-M", 5.0)
    assert 11 < r["decrochage_Hz"] < 13
