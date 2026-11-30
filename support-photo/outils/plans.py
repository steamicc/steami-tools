"""Génère les plans cotés de la potence (plans/<pièce>.svg) à partir de plans.scad.

OpenSCAD exporte les formes en gris clair cerclé de noir ; on les passe en noir plein
sur un fond blanc, pour qu'elles restent lisibles sur le thème sombre de GitHub.

Usage : python3 outils/plans.py [dossier]   (par défaut : plans/)
"""

import re
import subprocess
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
PLANS = ("bras", "socle", "support", "poteau")
STYLE_OPENSCAD = 'stroke="black" fill="lightgray" stroke-width="0.5"'
STYLE_PLAN = 'fill="black" stroke="none"'


def mettre_en_forme(svg: str) -> str:
    """Traits noirs pleins et fond blanc, sur la boîte du viewBox."""
    svg = svg.replace(STYLE_OPENSCAD, STYLE_PLAN)
    vue = re.search(r'viewBox="([-\d.]+) ([-\d.]+) ([-\d.]+) ([-\d.]+)"', svg)
    x, y, largeur, hauteur = (float(v) for v in vue.groups())
    fond = f'<rect x="{x}" y="{y}" width="{largeur}" height="{hauteur}" fill="white"/>\n'
    return svg.replace("<title>OpenSCAD Model</title>\n", "<title>Potence photo STeaMi</title>\n" + fond, 1)


def generer(plan: str, dossier: Path) -> Path:
    sortie = dossier / f"{plan}.svg"
    commande = ["openscad", "-o", str(sortie), "-D", f'plan="{plan}"', str(RACINE / "plans.scad")]
    resultat = subprocess.run(commande, capture_output=True, text=True, check=False)
    if resultat.returncode != 0 or "ERROR" in resultat.stderr or "WARNING" in resultat.stderr:
        raise RuntimeError(f"{plan} : {resultat.stderr}")
    sortie.write_text(mettre_en_forme(sortie.read_text()))
    return sortie


def main() -> None:
    dossier = Path(sys.argv[1]) if len(sys.argv) > 1 else RACINE / "plans"
    dossier.mkdir(parents=True, exist_ok=True)
    for plan in PLANS:
        print(generer(plan, dossier))


if __name__ == "__main__":
    main()
