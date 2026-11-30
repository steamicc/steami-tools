"""Contour de la carte (repère du Gerber), lu dans cad/carte_contour.json généré par outils/gerber_contour.py."""

import json
from functools import cache
from pathlib import Path

FICHIER = Path(__file__).resolve().parent / "carte_contour.json"


@cache
def lire():
    """Renvoie (bbox, contour) : bbox = ((xmin, ymin), (xmax, ymax)), contour = liste de (x, y)."""
    donnees = json.loads(FICHIER.read_text())
    bbox = tuple(tuple(p) for p in donnees["bbox"])
    contour = [tuple(p) for p in donnees["contour"]]
    return bbox, contour
