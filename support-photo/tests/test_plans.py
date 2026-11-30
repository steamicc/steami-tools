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


@pytest.fixture(scope="module")
def bras():
    return rendre_plan("bras")


def test_plan_du_bras_non_vide(bras):
    svg, _ = bras
    assert "<path" in svg.read_text()


@pytest.mark.parametrize(
    ("nom", "attendu"),
    [
        ("logement_largeur", 49.76 + 2 * 0.5),
        ("logement_longueur", 100.06 + 2 * 0.5),
        ("ouverture_anneau", 47.74 + 3),
        ("jonction_entraxe", 30),
        ("plot_hauteur", 17.08 - 7.48),
        ("plateau_epaisseur", 5),
    ],
)
def test_cotes_du_bras(bras, nom, attendu):
    _, cotes = bras
    assert cotes[nom][0] == pytest.approx(attendu, abs=0.01)
