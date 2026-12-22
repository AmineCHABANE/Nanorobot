"""Outil tout-en-un (appli/nanorobot.py) : la logique appelée par l'interface Windows."""
import os, sys, tempfile
import pytest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "appli"))
import nanorobot as N


def test_catalogue_et_recherche():
    tout = N.chercher()
    assert len(tout) >= 324
    assert len(N.domaines()) >= 19
    pinces = N.chercher("pince")
    assert pinces and all("pince" in (r["architecture"] + r["usage"]).lower() for r in pinces)
    edu = N.chercher(domaine="Éducation", imprimables_seulement=True)
    assert edu and all(r["domaine"] == "Éducation" and r["imprimable"] for r in edu)
    assert "Usage" in N.fiche_texte(tout[0]["id"])


def test_export_stl():
    ids = [r["id"] for r in N.chercher("CUB")][:2] + [r["id"] for r in N.chercher("ADN")][:1]
    with tempfile.TemporaryDirectory() as d:
        ecrits = N.exporter_stl(ids, d)
        assert len(ecrits) == 2                    # l'origami ADN n'est pas imprimable
        assert all(os.path.getsize(f) > 84 for f in ecrits)


def test_helice_sur_mesure():
    pb, perf = N.helice_sur_mesure(100, 30, 6, 3, 20, 6, 5)
    assert pb == [] and perf["decrochage_Hz"] > 0
    pb, perf = N.helice_sur_mesure(100, 30, 1, 3, 20, 6, 5)
    assert pb and perf is None
    with tempfile.TemporaryDirectory() as d:
        chemin = os.path.join(d, "h.stl")
        N.helice_sur_mesure(100, 30, 6, 3, 20, 6, 5, chemin=chemin)
        assert os.path.getsize(chemin) > 84


def test_bobines_essaim_pilote():
    sol = N.bobines(10, 30, 30, 3.0, 600)
    assert sol and all(s["spires"] <= 600 for s in sol)
    seq = N.essaim("TRI", [100, -200, 300])
    assert seq.startswith("SEQ CLEAR") and seq.endswith("SEQ RUN")
    assert "SEQ ADD 90" in N.essaim("TRI", [50, 20, -100, 40, 150, -60], deux_d=True)
    assert os.path.exists(N.chemin_pilote())


def test_caracterisation_depuis_csv():
    from recalage import vitesse_modele
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, "t.csv")
        with open(f, "w", encoding="utf-8") as fh:
            fh.write("f_Hz;t_s;x_um;y_um\n")
            for fr in (2, 4, 8, 12, 16, 24, 32):
                v = vitesse_modele(fr, 1.2, 15.0)
                for k in range(20):
                    fh.write(f"{fr};{k * 0.1:.1f};{v * k * 0.1:.3f};0\n")
        r = N.caracteriser_csv(f)
        assert r["decrochage_Hz"] == pytest.approx(15.0, rel=0.08)


def test_missions_nu1_dans_l_outil():
    ms = N.missions_disponibles()
    assert len(ms) >= 5 and all(os.path.exists(f) for _, _, f in ms)
    with tempfile.TemporaryDirectory() as d:
        svg = os.path.join(d, "carte.svg")
        txt, blocs = N.executer_mission(dict((i, f) for i, _, f in ms)["edu-defi-parcours"], tirages=3, chemin_svg=svg)
        assert "Réussite" in txt and os.path.getsize(svg) > 200
    assert blocs and blocs[0][0] == "SEQ CLEAR" and blocs[0][-1] == "SEQ RUN"


def test_mission_refusee_dans_l_outil():
    import json
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, "m.json")
        with open(f, "w", encoding="utf-8") as fo:
            json.dump({"id": "x", "titre": "x", "besoin": "x", "corps": {"robot": "EDU-04-CUM-S"}, "outil": "aucun",
                       "arene": {"type": "nature", "largeur_mm": 10, "hauteur_mm": 10},
                       "commande": {"champ_mT": 5}, "gestes": []}, fo)
        txt, blocs = N.executer_mission(f)
    assert txt.startswith("REFUSÉE") and blocs == []
