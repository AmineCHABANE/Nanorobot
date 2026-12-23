"""Missions NU-1 : garde-fous, simulation et sorties (scripts/missions.py)."""
import copy
import math
import json
import os

import pytest

import missions as M


def charger(nom):
    return M.charger_json(os.path.join(M.DOSSIER_MISSIONS, nom + ".json"))


TOUTES = [os.path.splitext(os.path.basename(f))[0] for f in M.lister_missions()]


def test_au_moins_six_missions_couvrant_les_besoins():
    assert len(TOUTES) >= 6
    prefixes = {n.split("-")[0] for n in TOUTES}
    assert {"eau", "agri", "diag", "fab", "edu"} <= prefixes


@pytest.mark.parametrize("nom", TOUTES)
def test_chaque_mission_est_valide_et_reussit_en_simulation(nom):
    m = charger(nom)
    r = M.simuler(m)
    assert r.duree_s > 0
    assert r.taux_reussite >= 0.8
    assert r.arret == "champ coupé en fin de mission"
    assert m["commande"]["duree_max_s"] >= r.duree_s
    for s in m.get("sources", []):
        assert s.startswith("https://")


@pytest.mark.parametrize("nom", TOUTES)
def test_simulation_reproductible(nom):
    a, b = M.simuler(charger(nom)), M.simuler(charger(nom))
    assert a.resume() == b.resume()


def test_outils_complets():
    outils = M.outils_par_id()
    for o in outils.values():
        for cle in ("nom", "fonction", "gestes", "capacite", "taux_prise", "facteur_vitesse", "statut"):
            assert cle in o, (o["id"], cle)
        assert 0 <= o["taux_prise"] <= 1
        assert 0 < o["facteur_vitesse"] <= 1


@pytest.mark.parametrize("modif, message", [
    ({"usage_sur_humain": True}, "humain"),
    ({"auto_replication": True}, "réplication"),
    ({"arene": {"type": "riviere", "largeur_mm": 60, "hauteur_mm": 60}}, "bac fermé"),
    ({"commande": {"champ_mT": 60}}, "1 à 50 mT"),
    ({"commande": {"champ_mT": 0.5}}, "1 à 50 mT"),
    ({"commande": {"champ_mT": float("nan")}}, "1 à 50 mT"),
    ({"outil": "laser"}, "outil inconnu"),
])
def test_garde_fous(modif, message):
    m = charger("eau-fragments-fond")
    m.update(modif)
    with pytest.raises(M.MissionInvalide, match=message):
        M.verifier(m)


def test_geste_inconnu_refuse():
    m = charger("eau-fragments-fond")
    m["gestes"].append({"geste": "liberer_dans_la_nature"})
    with pytest.raises(M.MissionInvalide, match="geste inconnu"):
        M.verifier(m)


def test_geste_imbrique_verifie_aussi():
    m = charger("eau-fragments-fond")
    m["gestes"][0]["faire"].append({"geste": "balayer"})
    with pytest.raises(M.MissionInvalide, match="ne sait pas faire"):
        M.verifier(m)


def test_mesure_par_bandelette_demande_le_porte_capteur():
    m = charger("diag-eau-gouttes")
    m["gestes"][0]["faire"][-1]["capteur"] = "bandelette"
    with pytest.raises(M.MissionInvalide, match="ne sait pas faire"):
        M.verifier(m)


def test_tri_ne_rapporte_que_les_billes_vertes():
    sim = M.Simulateur(charger("agri-tri-billes"))
    sim.executer()
    jaunes = [o for o in sim.objets if o.props["couleur"] == "jaune"]
    assert all(o.etat == "libre" and (o.x, o.y) == (o.x0, o.y0) for o in jaunes)
    vertes = [o for o in sim.objets if o.props["couleur"] == "verte"]
    assert all(o.etat in ("depose", "manque") for o in vertes)


def test_outil_qui_ne_prend_jamais_rien():
    r = M.Simulateur(charger("eau-fragments-fond"), facteur_prise=0.0).executer()
    assert r.objets_deposes == 0 and r.objets_manques == r.objets_cibles


def test_outil_moins_fiable_fait_baisser_la_reussite():
    m = charger("eau-huile-surface")
    assert M.simuler_repete(m, n=20, facteur_prise=0.5)["taux_moyen"] < M.simuler_repete(m, n=20)["taux_moyen"]


def _parcours_long(champ, repetitions):
    m = charger("edu-defi-parcours")
    m["commande"] = {"champ_mT": champ, "duree_max_s": 100_000}
    m["gestes"] = m["gestes"] * repetitions
    return m


def test_coupure_thermique_en_champ_fixe_a_10_mT():
    # Firmware, une bobine à rapport cyclique 1 : coupure après 300 ln 5 ≈ 483 s, reprise après 300 ln 2.
    sim = M.Simulateur(_parcours_long(10, 1))
    sim._actif(482.0, fixe=True)
    assert sim.r.pauses == 0
    sim._actif(1.0, fixe=True)
    assert sim.r.pauses == 1
    assert sim.r.duree_s - sim.r.duree_active_s == pytest.approx(300 * math.log(2))


def test_champ_tournant_ne_coupe_jamais():
    # Chaque bobine voit au plus d²/2 : charge plafonnée à 150, sous le seuil de 240.
    m = _parcours_long(20, 90)
    m["commande"]["calibration_mT"] = 20
    r = M.simuler(m)
    assert r.duree_active_s > 1000 and r.pauses == 0
    assert r.duree_s == pytest.approx(r.duree_active_s)


def test_champ_au_dessus_de_la_calibration_refuse():
    with pytest.raises(M.MissionInvalide, match="calibration"):
        M.verifier(_parcours_long(20, 1))


def test_gradient_prolonge_provoque_des_coupures():
    m = _mission_gradient(vers=(35, 30))
    m["commande"]["duree_max_s"] = 100_000
    m["gestes"] = [{"geste": "tirer", "vers": [30 + 10 * (i % 2), 30], "gradient": 1.0} for i in range(10_000)]
    r = M.simuler(m)
    assert r.pauses >= 2 and r.duree_s > r.duree_active_s


def test_repos_fait_redescendre_la_charge():
    sim = M.Simulateur(_parcours_long(10, 1))
    sim._actif(300)
    q = sim.q
    sim._inactif(300)
    assert sim.q == pytest.approx(q * __import__("math").exp(-1))


def test_diagnostic_mesure_chaque_puits():
    r = M.simuler(charger("diag-eau-gouttes"))
    assert [x["lieu"] for x in r.mesures] == ["pH", "nitrates", "chlore"]


def test_assemblage_pose_chaque_piece_a_sa_place():
    sim = M.Simulateur(charger("fab-assemblage-grille"))
    sim.executer()
    for o in sim.objets:
        if o.etat == "depose":
            assert (o.x, o.y) == tuple(o.props["destination"])


def test_cli_ecrit_svg_et_rapport(tmp_path):
    rapport = tmp_path / "r.md"
    assert M.main(["--svg", str(tmp_path), "--rapport", str(rapport)]) == 0
    for nom in TOUTES:
        contenu = (tmp_path / f"{nom}.svg").read_text(encoding="utf-8")
        assert contenu.startswith("<svg") and contenu.rstrip().endswith("</svg>")
    assert "| Mission |" in rapport.read_text(encoding="utf-8")


def test_cli_refuse_une_mission_dangereuse(tmp_path, capsys):
    m = charger("eau-fragments-fond")
    m["arene"]["type"] = "lac"
    f = tmp_path / "m.json"
    f.write_text(json.dumps(m), encoding="utf-8")
    assert M.main([str(f)]) == 1
    assert "REFUSÉE" in capsys.readouterr().err


def test_cli_accepte_des_outils_recales(tmp_path, capsys):
    outils = M.charger_json(M.FICHIER_OUTILS)
    for o in outils["outils"]:
        o["taux_prise"] = 0.0 if o["id"] == "pince" else o["taux_prise"]
    f = tmp_path / "outils.json"
    f.write_text(json.dumps(outils), encoding="utf-8")
    assert M.main(["--json", "--outils", str(f), os.path.join(M.DOSSIER_MISSIONS, "eau-fragments-fond.json")]) == 0
    assert json.loads(capsys.readouterr().out)["objets_deposes"] == 0


def test_cartographie_ph_mesure_les_six_points_dans_l_ordre():
    r = M.simuler(charger("agri-hydroponie-ph"))
    assert [x["lieu"] for x in r.mesures] == ["A1", "A2", "A3", "B3", "B2", "B1"]


def test_bioreacteur_sans_coupure():
    r = M.simuler(charger("labo-bioreacteur-algues"))
    assert r.pauses == 0 and r.duree_active_s > 600


def test_defi_classe_les_copies_et_refuse_les_tricheurs(tmp_path):
    epreuve = charger("eau-fragments-fond")
    bonne = copy.deepcopy(epreuve)
    lente = copy.deepcopy(epreuve)
    lente["gestes"][0]["ordre"] = "fichier"
    lente["gestes"][0]["faire"][2]["vers"] = "depot"
    tricheur = copy.deepcopy(epreuve)
    tricheur["objets"][0]["nombre"] = 2
    fichiers = []
    for nom, m in [("bonne", bonne), ("lente", lente), ("tricheur", tricheur)]:
        f = tmp_path / f"{nom}.json"
        f.write_text(json.dumps(m), encoding="utf-8")
        fichiers.append(str(f))
    c = M.classement(fichiers, epreuve, n=10)
    assert [l["copie"] for l in c] == ["bonne.json", "lente.json", "tricheur.json"]
    assert c[2]["points"] == 0 and "objets" in c[2]["refus"]
    assert 0 < c[1]["points"] < c[0]["points"] <= 1000


def test_points_bornes():
    parfait = {"taux_moyen": 1, "taux_pessimiste": 1, "duree_mediane_s": 0}
    assert M.points(parfait, 100) == 1000
    assert M.points({"taux_moyen": 1, "taux_pessimiste": 1, "duree_mediane_s": 100}, 100) == 900
    assert M.points({"taux_moyen": 0, "taux_pessimiste": 0, "duree_mediane_s": 1e9}, 100) == 0


def test_essais_limites_par_l_epreuve():
    m = charger("eau-fragments-fond")
    m["gestes"][0]["faire"][1]["essais_max"] = 50
    with pytest.raises(M.MissionInvalide, match="au plus 5"):
        M.verifier_exigences(m, M.simuler(m))


@pytest.mark.parametrize("modif, message", [
    (lambda m: m["gestes"][0]["faire"].__setitem__(4, {"geste": "agiter", "duree_s": 5}), "au moins 20 s"),
    (lambda m: m["gestes"][0]["faire"].__setitem__(5, {"geste": "mesurer", "capteur": "camera", "duree_s": 5}), "au moins 30 s"),
    (lambda m: m["gestes"][0]["faire"].pop(5), "mesures manquantes"),
])
def test_exigences_de_l_epreuve_diagnostic(modif, message):
    m = charger("diag-eau-gouttes")
    modif(m)
    with pytest.raises(M.MissionInvalide, match=message):
        M.verifier_exigences(m, M.simuler(m))


def test_corps_impose_par_l_epreuve():
    m = charger("fab-assemblage-grille")
    m["corps"]["robot"] = "EDU-04-CUM-L"
    with pytest.raises(M.MissionInvalide, match="non autorisé"):
        M.verifier_exigences(m, M.simuler(m))


def _mission_gradient(liquide="glycérine", gradient=0.5, vers=(35, 30), kit=True):
    m = charger("edu-defi-parcours")
    m["arene"].update({"liquide": liquide, "depart": [40, 30]})
    m["corps"] = {"robot": "EDU-04-CUM-M"}
    m["kit_gradient"] = kit
    m["gestes"] = [{"geste": "tirer", "vers": list(vers), "gradient": gradient}]
    return m


def test_tirer_en_glycerine_suit_les_chiffres_du_banc():
    r = M.simuler(_mission_gradient())          # 5 mm sur X à 50 % : (2,2 - 0,9) mN -> 24,8 mm/s
    assert r.duree_active_s == pytest.approx(5 / (84 * 1.3 / 4.4), rel=1e-6)


def test_tirer_decoupe_en_deux_axes_et_y_est_plus_faible():
    r = M.simuler(_mission_gradient(vers=(35, 35)))
    vx, vy = 84 * (2.2 - 0.9) / 4.4, 84 * (2.2 * 0.8 - 0.9) / 4.4
    assert r.duree_active_s == pytest.approx(5 / vx + 5 / vy, rel=1e-6)
    assert r.trajectoire[-2:] == [(35.0, 30.0), (35.0, 35.0)]


@pytest.mark.parametrize("kw, message", [
    ({"gradient": 0.2}, "ne décolle pas"),
    ({"kit": False}, "kit gradient"),
])
def test_tirer_garde_fous(kw, message):
    with pytest.raises(M.MissionInvalide, match=message):
        M.verifier(_mission_gradient(**kw))


def test_tirer_hors_zone_utile_refuse():
    with pytest.raises(M.MissionInvalide, match="zone utile"):
        M.simuler(_mission_gradient(vers=(10, 30)))


def test_tirer_trop_faible_sur_y():
    # 25 % sur Y : 4,4 × 0,25 × 0,8 = 0,88 mN, sous le frottement de 0,9 mN.
    with pytest.raises(M.MissionInvalide, match="trop faible"):
        M.simuler(_mission_gradient(gradient=0.25, vers=(40, 35)))


def test_patineur_va_a_10_mm_s_a_4_pourcent():
    sim = M.Simulateur(charger("eau-patineur-flottants"))
    assert sim.vx == pytest.approx(10, abs=0.3)
    assert sim.vy < sim.vx
    r = sim.executer()
    assert r.taux_reussite >= 0.75 and r.duree_s > r.duree_active_s   # glissades en roue libre


@pytest.mark.parametrize("modif, message", [
    (lambda m: m.pop("kit_gradient"), "kit gradient"),
    (lambda m: m["commande"].update(gradient=0.0005), "commande.gradient"),
    (lambda m: m["arene"].update(largeur_mm=60), "zone utile"),
    (lambda m: m["gestes"].append({"geste": "tirer", "vers": [10, 10]}), "déjà par gradient"),
])
def test_patineur_garde_fous(modif, message):
    m = charger("eau-patineur-flottants")
    modif(m)
    with pytest.raises(M.MissionInvalide, match=message):
        M.verifier(m)


def test_patineur_se_deplace_un_axe_a_la_fois():
    sim = M.Simulateur(charger("eau-patineur-flottants"))
    sim.executer()
    pts = sim.r.trajectoire
    assert all(a[0] == b[0] or a[1] == b[1] for a, b in zip(pts, pts[1:]))
