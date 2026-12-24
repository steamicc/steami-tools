"""Pièces à imprimer (STL), STEP et plans cotés générés par cad/exporter.py : à jour et justes."""

import json
from pathlib import Path

import pytest

pytest.importorskip("build123d")

from build123d import import_step  # noqa: E402

from cad.exporter import fond_blanc, pieces  # noqa: E402
from cad.parametres import PARAMS  # noqa: E402
from cad.plans import PLANS, texte_cote  # noqa: E402

RACINE = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="module")
def releves():
    return {nom: fabriquer(PARAMS).releve() for nom, fabriquer in PLANS.items()}


@pytest.fixture(scope="module")
def cotes(releves):
    return {nom: r["cotes"] for nom, r in releves.items()}


@pytest.mark.parametrize(
    ("plan", "nom", "attendu"),
    [
        ("bras", "logement_largeur", 49.76 + 2 * 0.5),
        ("bras", "logement_longueur", 100.06 + 2 * 0.5),
        ("bras", "ouverture_anneau", 47.74 + 3),
        ("bras", "jonction_entraxe", 30),
        ("bras", "plot_hauteur", 17.08 - 7.48),
        ("bras", "plateau_epaisseur", 5),
        ("socle", "socle_epaisseur", 16),
        ("socle", "logement_profondeur", 13),
        ("socle", "empreinte_profondeur", 5),
        ("socle", "empreinte_largeur", 44 + 2 * 0.2),
        ("socle", "pions_entraxe", 55),
        ("socle", "boussole_creux", 20 + 2 * 0.15),
        ("support", "rainure_j8", 16.22 + 2 * 1),
        ("support", "rainure_jacdac", 9.53 + 2 * 1),
        ("support", "rainure_usb", 14),
        ("support", "creux", 11),
        ("support", "cuvette_profondeur", 1.6),
        ("support", "support_epaisseur", 13),
        ("support", "trou_pion", 4 + 2 * 0.1),
        ("support", "boutonniere_longueur", 4 + 2 * 0.1 + 2 * 2),
        ("poteau", "semelle_largeur", 44),
        ("poteau", "semelle_epaisseur", 8),
        ("poteau", "jonction_entraxe", 30),
        ("poteau", "vis_pied_entraxe_y", 20),
        ("plateau-carte", "plateau_epaisseur", 13),
        ("plateau-carte", "pion_pile", 4),
        ("plateau-carte", "traverse", 60 - (30.54 + 18.5 + 1)),
        ("plateau-carte", "passage_cable", 5.5),
        ("plateau-carte", "rebord_epaisseur", 2.5),
        ("plateau-jacdac", "grille_pas", 10),
        ("plateau-jacdac", "trou_tige", 4 + 2 * 0.1),  # trou 3 de l'éprouvette (2026-12-22)
        ("plateau-jacdac", "table_epaisseur", 4),
        ("plateau-jacdac", "hauteur", 13),
    ],
)
def test_cotes(cotes, plan, nom, attendu):
    assert cotes[plan][nom] == pytest.approx(attendu, abs=0.01)


def test_pieces_de_rangement_exportees():
    assert {"plateau-carte", "plateau-jacdac", "picot", "potelet", "eprouvette-jacdac", "eprouvette-trous"} <= set(pieces())


@pytest.mark.parametrize("plan", list(PLANS))
def test_plans_a_jour(releves, plan):
    # les plans versionnés (plans/) doivent être régénérés après toute modification du modèle :
    # python -m cad.exporter --plans. Le relevé contient les cotes et l'empreinte des coupes dessinées
    # (aire et centre de chaque face) : un creux déplacé sans changer de cote est vu aussi.
    versionne = json.loads((RACINE / "plans" / f"{plan}.cotes.json").read_text())
    assert versionne == releves[plan], "plan périmé : lancer python -m cad.exporter --plans"
    assert "<path" in (RACINE / "plans" / f"{plan}.svg").read_text()


@pytest.mark.parametrize("nom", list(pieces()))
def test_step_a_jour(nom):
    # les STEP versionnés (step/) doivent être régénérés après toute modification : python -m cad.exporter --step
    piece = pieces()[nom]()
    lu = import_step(str(RACINE / "step" / f"{nom}.step"))
    assert lu.volume == pytest.approx(piece.volume, rel=1e-6), "STEP périmé : lancer python -m cad.exporter --step"
    # un creux déplacé ne change ni le volume ni la boîte : on mesure la différence symétrique
    assert (piece - lu).volume + (lu - piece).volume < 1e-3, "STEP périmé : lancer python -m cad.exporter --step"


def test_texte_cote():
    # au centième, arrondi au demi supérieur, avec une virgule, sans zéros inutiles
    assert texte_cote(12.345) == "12,35"
    assert texte_cote(2.675) == "2,68"
    assert texte_cote(30) == "30"
    assert texte_cote(9.6) == "9,6"


def test_fond_blanc():
    svg = '<svg width="10mm" height="5mm" viewBox="-1.5e+01  -2 10 5" xmlns="x">\n<g></g></svg>'
    assert '<rect x="-1.5e+01" y="-2" width="10" height="5" fill="white"/>' in fond_blanc(svg)
    for plan in PLANS:
        assert 'fill="white"' in (RACINE / "plans" / f"{plan}.svg").read_text()


@pytest.fixture(scope="module")
def stl_regeneres(tmp_path_factory):
    from cad.exporter import exporter_stl

    dossier = tmp_path_factory.mktemp("stl")
    exporter_stl(dossier)
    return dossier


@pytest.mark.parametrize("nom", list(pieces()))
def test_stl_a_jour(nom, stl_regeneres):
    # les STL versionnés (stl/) doivent être régénérés après toute modification : python -m cad.exporter --stl
    from outils_stl import mesures_stl, triangles_tries

    versionne = RACINE / "stl" / f"{nom}.stl"
    assert versionne.exists(), f"{versionne} manquant : lancer python -m cad.exporter --stl"
    regenere, attendu = triangles_tries(stl_regeneres / f"{nom}.stl"), triangles_tries(versionne)
    if len(regenere) == len(attendu) and (regenere == attendu).all():
        return
    # même solide découpé autrement : le maillage d'OCCT bascule parfois d'une machine à l'autre
    assert len(regenere) == len(attendu), "STL périmé : lancer python -m cad.exporter --stl"
    a, b = mesures_stl(stl_regeneres / f"{nom}.stl"), mesures_stl(versionne)
    assert a == pytest.approx(b, rel=1e-7, abs=1e-6), "STL périmé : lancer python -m cad.exporter --stl"
