import json, os, subprocess, sys, tempfile
from catalogue import construire, USAGES, ARCH

def test_centaines_de_robots_uniques():
    robots = [r for r, _, _ in construire()]
    ids = [r["id"] for r in robots]
    assert len(robots) >= 200 and len(set(ids)) == len(ids)
    assert len({r["domaine"] for r in robots}) >= 15

def test_architectures_connues():
    for _, _, _, archs, _, _ in USAGES:
        assert all(a in ARCH for a in archs.split())

def test_sante_porte_un_avertissement():
    for r, _, _ in construire():
        if r["id"].startswith("SAN"):
            assert "éthique" in r["surete"]

def test_generation_complete():
    racine = os.path.join(os.path.dirname(__file__), "..")
    with tempfile.TemporaryDirectory() as d:
        subprocess.run([sys.executable, "scripts/catalogue.py", "--sortie", d, "--stl", os.path.join(d, "stl")],
                       cwd=racine, check=True, capture_output=True)
        cat = json.load(open(os.path.join(d, "catalogue.json"), encoding="utf-8"))
        stl = os.listdir(os.path.join(d, "stl"))
        assert len(stl) == sum(r["imprimable"] for r in cat)
