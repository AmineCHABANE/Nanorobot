"""Compile le firmware sur PC avec un Arduino simulé et exécute ses tests."""
import os, shutil, subprocess, tempfile
import pytest

RACINE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")

@pytest.mark.skipif(not shutil.which("g++"), reason="g++ absent")
def test_firmware_sur_pc():
    with tempfile.TemporaryDirectory() as d:
        exe = os.path.join(d, "test_firmware")
        subprocess.run(["g++", "-std=c++17", "-Wall", "-I", "tests/firmware", "tests/firmware/test_firmware.cpp", "-o", exe],
                       cwd=RACINE, check=True, capture_output=True, text=True)
        r = subprocess.run([exe], capture_output=True, text=True, timeout=120)
        assert r.returncode == 0, r.stderr


@pytest.mark.skipif(not shutil.which("g++"), reason="g++ absent")
def test_mode_gradient_sur_pc():
    with tempfile.TemporaryDirectory() as d:
        exe = os.path.join(d, "test_gradient")
        subprocess.run(["g++", "-std=c++17", "-Wall", "-DKIT_GRADIENT=1", "-I", "tests/firmware",
                        "tests/firmware/test_gradient.cpp", "-o", exe], cwd=RACINE, check=True, capture_output=True, text=True)
        r = subprocess.run([exe], capture_output=True, text=True, timeout=120)
        assert r.returncode == 0, r.stderr


@pytest.mark.skipif(not shutil.which("g++"), reason="g++ absent")
def test_surveillance_du_champ_sur_pc():
    with tempfile.TemporaryDirectory() as d:
        exe = os.path.join(d, "test_champ")
        subprocess.run(["g++", "-std=c++17", "-Wall", "-DSURVEILLANCE_CHAMP=1", "-I", "tests/firmware",
                        "tests/firmware/test_champ.cpp", "-o", exe], cwd=RACINE, check=True, capture_output=True, text=True)
        r = subprocess.run([exe], capture_output=True, text=True, timeout=120)
        assert r.returncode == 0, r.stderr
