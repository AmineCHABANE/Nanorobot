"""Chaque forme doit être imprimable : coques fermées, une seule pièce, détails assez gros, taille compatible."""
import os, tempfile
import numpy as np
import pytest
trimesh = pytest.importorskip("trimesh")
import formes as F
from catalogue import ARCH, detail_min, DETAIL_MIN_IMPRIMABLE, VOLUME_MAX
from helice import Helice

CAS = [(a, t, p) for a, A in ARCH.items() if A["forme"] for t, p in A["tailles"].items()]
IDS = [f"{a}-{t}" for a, t, _ in CAS]

def maillage(a, p):
    tris = ARCH[a]["forme"](*p)
    v = np.array(tris, dtype=float).reshape(-1, 3)
    return trimesh.Trimesh(v, np.arange(len(v)).reshape(-1, 3), process=True)

@pytest.fixture(scope="module", params=CAS, ids=IDS)
def cas(request):
    a, t, p = request.param
    m = maillage(a, p)
    return a, p, m, m.split(only_watertight=False)

def test_coques_fermees_et_orientees(cas):
    _, _, _, coques = cas
    for c in coques:
        assert c.is_watertight, "coque ouverte : le trancheur ne saura pas la remplir"
        assert c.volume > 0, "normales inversées"

def test_une_seule_piece(cas):
    """Les coques doivent se chevaucher (pas seulement se toucher) pour former un seul objet."""
    a, _, _, coques = cas
    import networkx as nx
    g = nx.Graph(); g.add_nodes_from(range(len(coques)))
    for i, c in enumerate(coques):
        pts = trimesh.sample.sample_surface(c, 1500, seed=1)[0]
        for j in range(i):
            if np.any(coques[j].contains(pts)):
                g.add_edge(i, j)
    attendu = ARCH[a].get("pieces", 1)    # le duo = deux robots séparés, voulu
    assert nx.number_connected_components(g) == attendu, "le robot se brise en plusieurs morceaux"

def test_details_imprimables(cas):
    a, p, _, _ = cas
    assert detail_min(a, p) >= DETAIL_MIN_IMPRIMABLE[ARCH[a]["unite"]]

def test_tient_dans_le_volume_d_impression(cas):
    a, _, m, _ = cas
    assert all(e <= lim for e, lim in zip(sorted(m.extents), sorted(VOLUME_MAX[ARCH[a]["unite"]])))

def test_spires_ne_se_touchent_pas():
    for a in ("NAG", "CAG", "FOU"):
        for p in ARCH[a]["tailles"].values():
            assert Helice(*p[:6]).verifier() == []

def test_stl_relu_a_l_identique():
    tris = F.nageur(100, 30, 6, 3, 20, 6)
    with tempfile.TemporaryDirectory() as d:
        chemin = os.path.join(d, "t.stl")
        F.ecrire_stl(chemin, tris)
        m = trimesh.load(chemin)
        assert len(m.faces) == len(tris)
        assert os.path.getsize(chemin) == 84 + 50 * len(tris)


@pytest.mark.parametrize("a", [a for a, A in ARCH.items() if A["forme"]])
def test_union_booleenne_un_seul_volume(a):
    """v0.6 : après union, le STL exporté est un volume fermé par pièce, sans recouvrement interne."""
    pytest.importorskip("manifold3d")
    p = ARCH[a]["tailles"]["M"]
    tris = F.unir(ARCH[a]["forme"](*p))
    v = np.array(tris, dtype=float).reshape(-1, 3)
    m = trimesh.Trimesh(v, np.arange(len(v)).reshape(-1, 3), process=True)
    corps = m.split(only_watertight=False)
    assert len(corps) == ARCH[a].get("pieces", 1)
    assert all(c.is_watertight and c.volume > 0 for c in corps)
    avant = sum(c.volume for c in maillage(a, p).split(only_watertight=False))
    assert m.volume <= avant * 1.001, "l'union ne doit jamais ajouter de matière"
