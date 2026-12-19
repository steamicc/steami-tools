"""Exporte les livrables du modèle build123d : pièces à imprimer (stl/*.stl), STEP (step/*.step) et plans
cotés (plans/*.svg et *.cotes.json).

Usage, depuis support-photo/ : python -m cad.exporter [--stl] [--step] [--plans]   (sans option : tout)
"""

import argparse
import json
import re
from dataclasses import replace
from pathlib import Path

from build123d import export_step, export_stl

from cad import cale, jacdac, plateau, poteau, socle, support, tete
from cad.parametres import PARAMS
from cad.plans import PLANS

RACINE = Path(__file__).resolve().parents[1]


def pieces(p=PARAMS):
    """Pièces à imprimer, posées à plat, par nom de fichier."""
    liste = {
        "gabarit": lambda: tete.bras_a_plat(p),
        "socle": lambda: socle.socle_a_plat(p),
        "support-v1c": lambda: support.support_v1c_a_plat(p),
        "poteau": lambda: poteau.poteau_a_plat(p),
        "gabarit-carte": lambda: support.gabarit_carte_a_plat(p),
        "plateau-carte": lambda: plateau.plateau_carte_a_plat(p),
        "plateau-jacdac": lambda: jacdac.plateau_jacdac_a_plat(p),
        "picot": lambda: jacdac.picot_a_plat(p),
        "potelet": lambda: jacdac.potelet_a_plat(p),
        "eprouvette-jacdac": lambda: plateau.eprouvette_jacdac_a_plat(p),
        "eprouvette-trous": lambda: jacdac.eprouvette_trous_a_plat(p),
    }
    for e in range(1, 6):
        liste[f"cale-{e}"] = lambda e=e: cale.cale(replace(p, cale_epaisseur=e))
    return liste


def fond_blanc(svg):
    """Ajoute un fond blanc sur la boîte du viewBox : le plan reste lisible sur le thème sombre de GitHub."""
    nombre = r"([-+\d.eE]+)"
    vue = re.search(rf'viewBox="\s*{nombre}\s+{nombre}\s+{nombre}\s+{nombre}\s*"', svg)
    if vue is None:
        raise ValueError("SVG sans viewBox lisible : impossible d'ajouter le fond blanc")
    x, y, largeur, hauteur = vue.groups()
    debut = svg.index(">", vue.end()) + 1
    return svg[:debut] + f'\n<rect x="{x}" y="{y}" width="{largeur}" height="{hauteur}" fill="white"/>' + svg[debut:]


def exporter_plans(dossier=RACINE / "plans", p=PARAMS):
    dossier.mkdir(parents=True, exist_ok=True)
    for nom, fabriquer in PLANS.items():
        plan = fabriquer(p)
        chemin, releve = dossier / f"{nom}.svg", dossier / f"{nom}.cotes.json"
        texte = json.dumps(plan.releve(), indent=2, ensure_ascii=False) + "\n"
        if chemin.exists() and releve.exists() and releve.read_text() == texte:
            continue  # plan inchangé : l'ordre des chemins SVG varie d'un export à l'autre, on ne réécrit pas
        plan.ecrire(chemin)
        chemin.write_text(fond_blanc(chemin.read_text()))
        releve.write_text(texte)
        print(chemin)


def exporter_step(dossier=RACINE / "step", p=PARAMS):
    dossier.mkdir(parents=True, exist_ok=True)
    for nom, fabriquer in pieces(p).items():
        chemin = dossier / f"{nom}.step"
        export_step(fabriquer(), str(chemin))
        # horodatage fixe dans l'en-tête : un export sans changement de forme laisse le fichier identique
        texte = re.sub(r"(FILE_NAME\('[^']*',)'[^']*'", r"\1'2000-01-01T00:00:00'", chemin.read_text(), count=1)
        chemin.write_text(texte)
        print(chemin)


def exporter_stl(dossier=RACINE / "stl", p=PARAMS):
    dossier.mkdir(parents=True, exist_ok=True)
    for nom, fabriquer in pieces(p).items():
        chemin = dossier / f"{nom}.stl"
        if not export_stl(fabriquer(), str(chemin)):
            raise RuntimeError(f"échec de l'export de {chemin}")
        print(chemin)


def main():
    arguments = argparse.ArgumentParser(description=__doc__)
    arguments.add_argument("--plans", action="store_true", help="plans cotés seulement")
    arguments.add_argument("--step", action="store_true", help="STEP seulement")
    arguments.add_argument("--stl", action="store_true", help="STL seulement")
    choix = arguments.parse_args()
    tout = not (choix.plans or choix.step or choix.stl)
    if choix.stl or tout:
        exporter_stl()
    if choix.plans or tout:
        exporter_plans()
    if choix.step or tout:
        exporter_step()


if __name__ == "__main__":
    main()
