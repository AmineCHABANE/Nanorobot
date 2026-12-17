@echo off
rem Lance l'outil tout-en-un depuis les sources (Python 3 installé depuis python.org, case « Add to PATH » cochée).
rem Pour la version sans installation, télécharger Nanorobot.exe (voir appli/README.md).
cd /d "%~dp0\.."
python -m pip install --quiet --upgrade numpy trimesh manifold3d networkx scipy
python appli\nanorobot.py
if errorlevel 1 pause
