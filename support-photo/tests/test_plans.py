"""Plans cotés (SVG) des pièces de la potence, générés par plans.scad."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

from openscad import rendre_plan  # noqa: E402


def test_texte_cote():
    # une cote de 12,345 mm s'affiche au centième, avec une virgule
    _, cotes = rendre_plan("essai")
    valeur, texte = cotes["essai"]
    assert valeur == pytest.approx(12.35)
    assert texte == "12,35"
