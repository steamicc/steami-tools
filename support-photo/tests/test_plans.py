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


@pytest.fixture(scope="module")
def socle():
    return rendre_plan("socle")


@pytest.fixture(scope="module")
def poteau():
    return rendre_plan("poteau")


@pytest.fixture(scope="module")
def support():
    return rendre_plan("support")


@pytest.mark.parametrize(
    ("nom", "attendu"),
    [
        ("socle_epaisseur", 16),
        ("logement_profondeur", 13),
        ("empreinte_profondeur", 5),
        ("empreinte_largeur", 44 + 2 * 0.2),
        ("pions_entraxe", 55),
        ("boussole_creux", 20 + 2 * 0.15),
    ],
)
def test_cotes_du_socle(socle, nom, attendu):
    _, cotes = socle
    assert cotes[nom][0] == pytest.approx(attendu, abs=0.01)


@pytest.mark.parametrize(
    ("nom", "attendu"),
    [
        ("rainure_j8", 16.22 + 2 * 1),
        ("rainure_jacdac", 9.53 + 2 * 1),
        ("rainure_usb", 14),
        ("creux", 11),
        ("cuvette_profondeur", 1.6),
        ("support_epaisseur", 13),
        ("trou_pion", 4 + 2 * 0.2),
        ("boutonniere_longueur", 4 + 2 * 0.2 + 2 * 2),
    ],
)
def test_cotes_du_support(support, nom, attendu):
    _, cotes = support
    assert cotes[nom][0] == pytest.approx(attendu, abs=0.01)


@pytest.mark.parametrize(
    ("nom", "attendu"),
    [
        ("semelle_largeur", 44),
        ("semelle_epaisseur", 8),
        ("jonction_entraxe", 30),
        ("vis_pied_entraxe_y", 20),
    ],
)
def test_cotes_du_poteau(poteau, nom, attendu):
    _, cotes = poteau
    assert cotes[nom][0] == pytest.approx(attendu, abs=0.01)


@pytest.mark.parametrize("plan", ["bras", "socle", "support", "poteau"])
def test_svg_a_jour(plan, tmp_path):
    # les SVG versionnés dans plans/ doivent être régénérés après toute modification du modèle :
    # python3 outils/plans.py
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "outils"))
    import plans

    regenere = plans.generer(plan, tmp_path)
    versionne = Path(__file__).resolve().parents[1] / "plans" / f"{plan}.svg"
    assert versionne.exists(), f"{versionne} manquant : lancer python3 outils/plans.py"
    assert regenere.read_text() == versionne.read_text(), "plan périmé : lancer python3 outils/plans.py"
