"""Fuzzing : des paramètres tirés au hasard (60 % à 160 % des tailles du catalogue) doivent toujours
donner un robot imprimable d'un seul tenant. Ce test a trouvé 20 robots cassés en v0.4."""
import random
import numpy as np
import pytest
trimesh = pytest.importorskip("trimesh")
nx = pytest.importorskip("networkx")
from catalogue import ARCH

CAS = []
rng = random.Random(2026)
for a, A in ARCH.items():
    if not A["forme"]:
        continue
    for k in range(4):
        base = rng.choice(list(A["tailles"].values()))
        CAS.append((a, tuple(round(x * rng.uniform(0.6, 1.6), 2) for x in base)))

@pytest.mark.parametrize("a,p", CAS, ids=[f"{a}-{i % 4}" for i, (a, _) in enumerate(CAS)])
def test_parametres_aleatoires(a, p):
    v = np.array(ARCH[a]["forme"](*p), dtype=float).reshape(-1, 3)
    m = trimesh.Trimesh(v, np.arange(len(v)).reshape(-1, 3), process=True)
    coques = m.split(only_watertight=False)
    assert all(c.is_watertight and c.volume > 0 for c in coques)
    g = nx.Graph(); g.add_nodes_from(range(len(coques)))
    for i, c in enumerate(coques):
        pts = trimesh.sample.sample_surface(c, 800, seed=1)[0]
        for j in range(i):
            if np.any(coques[j].contains(pts)):
                g.add_edge(i, j)
    assert nx.number_connected_components(g) == ARCH[a].get("pieces", 1)
