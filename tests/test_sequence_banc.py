"""Traduction d'une mission NU-1 simulée en blocs SEQ acceptés par le firmware."""
import math, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import missions as M

FIRMWARE = os.path.join(os.path.dirname(__file__), "..", "controle", "firmware", "champ_tournant", "champ_tournant_main.cpp")


def _etapes(bloc):
    return [tuple(float(x) for x in l.split()[2:]) for l in bloc if l.startswith("SEQ ADD")]


def test_limites_du_firmware_lues_dans_le_source():
    src = open(FIRMWARE, encoding="utf-8").read()
    assert f"SEQ_MAX = {M.SEQ_MAX}" in src
    assert re.search(r"DUREE_MAX_MS\s*=\s*10UL?\s*\*\s*60", src) or "600000" in src


def test_parcours_caps_et_durees():
    m = M.charger_json(os.path.join(M.DOSSIER_MISSIONS, "edu-defi-parcours.json"))
    r = M.simuler(m)
    (bloc,) = M.sequence_banc(m, r)
    et = _etapes(bloc)
    assert len(et) == 6
    cap, tangage, f, b, ms = et[0]
    assert math.isclose(cap, math.degrees(math.atan2(45, 15)), abs_tol=0.1) and tangage == 0
    assert f == m["commande"]["frequence_Hz"] and b == m["commande"]["champ_mT"]
    # durée totale = distance / vitesse
    assert math.isclose(sum(e[4] for e in et) / 1000, r.distance_mm / r.vitesse_mm_s, rel_tol=0.01)


def test_toutes_les_missions_tiennent_dans_les_blocs():
    for f in M.lister_missions():
        m = M.charger_json(f)
        try:
            r = M.simuler(m)
        except M.MissionInvalide:
            continue
        blocs = M.sequence_banc(m, r)
        dist = 0.0
        for bl in blocs:
            et = _etapes(bl)
            assert bl[0] == "SEQ CLEAR" and bl[-1] == "SEQ RUN"
            assert 1 <= len(et) <= M.SEQ_MAX
            assert sum(e[4] for e in et) <= M.SEQ_DUREE_MAX_MS
            assert all(0 <= e[0] < 360 and 1 <= e[3] <= 50 for e in et)
            dist += sum(e[4] for e in et) / 1000 * r.vitesse_mm_s
        assert math.isclose(dist, r.distance_mm, rel_tol=0.02, abs_tol=0.5), m["id"]


def test_troncons_alignes_fusionnes():
    r = M.Rapport("t", "t", vitesse_mm_s=1.0, trajectoire=[(0, 0), (1, 0), (3, 0), (3, 2)])
    m = {"commande": {"champ_mT": 5, "frequence_Hz": 3}}
    (bloc,) = M.sequence_banc(m, r)
    assert bloc[1:-1] == ["SEQ ADD 0.0 0 3 5 3000", "SEQ ADD 90.0 0 3 5 2000"]


def test_longue_mission_coupee_en_blocs():
    pts = [(0, 0)] + [((i % 2) * 50.0, float(i)) for i in range(1, 80)]
    r = M.Rapport("t", "t", vitesse_mm_s=0.1, trajectoire=pts)
    blocs = M.sequence_banc({"commande": {"champ_mT": 5}}, r)
    assert len(blocs) > 2
    assert all(len(_etapes(b)) <= 32 and sum(e[4] for e in _etapes(b)) <= 600000 for b in blocs)
