"""Génère le fichier de version Windows (onglet « Détails » des propriétés de Nanorobot.exe) pour PyInstaller.

    python appli/version_windows.py build/version.txt
"""
import os, re, sys

ICI = os.path.dirname(os.path.abspath(__file__))
EDITEUR = "Projet Nanorobot (Amine Chabane)"
PRODUIT = "Nanorobot"
DEPOT = "https://github.com/AmineCHABANE/Nanorobot"


def version():
    with open(os.path.join(ICI, "nanorobot.py"), encoding="utf-8") as f:
        v = re.search(r'^VERSION = "(\d+)\.(\d+)"', f.read(), re.M)
    return int(v.group(1)), int(v.group(2)), 0, 0


def contenu(build=0):
    a, b, c, _ = version()
    t = (a, b, c, build)
    txt = ".".join(map(str, t))
    champs = [("CompanyName", EDITEUR), ("FileDescription", "Nanorobot : microrobots magnétiques imprimables, outil tout-en-un"),
              ("FileVersion", txt), ("InternalName", "Nanorobot"), ("LegalCopyright", "© 2026 Amine Chabane. Logiciel MIT, matériel CERN-OHL-S-2.0"),
              ("OriginalFilename", "Nanorobot.exe"), ("ProductName", PRODUIT), ("ProductVersion", txt), ("Comments", DEPOT)]
    chaines = ",\n".join(f"          StringStruct('{k}', '{v}')" for k, v in champs)
    return f"""VSVersionInfo(
  ffi=FixedFileInfo(filevers={t}, prodvers={t}, mask=0x3f, flags=0x0, OS=0x40004, fileType=0x1, subtype=0x0, date=(0, 0)),
  kids=[
    StringFileInfo([StringTable('040C04B0', [
{chaines}
    ])]),
    VarFileInfo([VarStruct('Translation', [0x040C, 1200])])
  ]
)
"""


if __name__ == "__main__":
    build = int(os.environ.get("GITHUB_RUN_NUMBER", "0")) % 65536
    os.makedirs(os.path.dirname(os.path.abspath(sys.argv[1])), exist_ok=True)
    with open(sys.argv[1], "w", encoding="utf-8") as f:
        f.write(contenu(build))
    print(".".join(map(str, version()[:3])) + f".{build}")
