"""Teste le protocole de l'interface web avec Node (node --test)."""
import os, shutil, subprocess
import pytest

@pytest.mark.skipif(not shutil.which("node"), reason="node absent")
def test_protocole_web():
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "controle", "web")
    r = subprocess.run(["node", "--test", "protocole.test.js"], cwd=d, capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, r.stdout + r.stderr
