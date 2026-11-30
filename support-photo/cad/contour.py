"""Contour de la carte (repère du Gerber), lu dans scad/carte_contour.scad généré par outils/gerber_contour.py."""

import re
from functools import cache
from pathlib import Path

FICHIER = Path(__file__).resolve().parents[1] / "scad" / "carte_contour.scad"
_POINT = re.compile(r"\[\s*(-?[\d.]+)\s*,\s*(-?[\d.]+)\s*\]")


@cache
def lire():
    """Renvoie (bbox, contour) : bbox = ((xmin, ymin), (xmax, ymax)), contour = liste de (x, y)."""
    texte = FICHIER.read_text()
    bbox_texte = texte[texte.index("carte_bbox") : texte.index(";", texte.index("carte_bbox"))]
    contour_texte = texte[texte.index("carte_contour") : texte.index(";", texte.index("carte_contour"))]
    bbox = tuple((float(x), float(y)) for x, y in _POINT.findall(bbox_texte))
    contour = [(float(x), float(y)) for x, y in _POINT.findall(contour_texte)]
    return bbox, contour
