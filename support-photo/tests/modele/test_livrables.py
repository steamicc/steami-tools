"""Plans cotés et STEP générés par cad/exporter.py : cotes justes et fichiers versionnés à jour."""

import json
from pathlib import Path

import pytest

pytest.importorskip("build123d")

from build123d import import_step  # noqa: E402

from cad.exporter import pieces  # noqa: E402
from cad.parametres import PARAMS  # noqa: E402
from cad.plans import PLANS  # noqa: E402

RACINE = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="module")
def cotes():
    return {nom: fabriquer(PARAMS).cotes for nom, fabriquer in PLANS.items()}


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
    ],
)
def test_cotes(cotes, plan, nom, attendu):
    assert cotes[plan][nom] == pytest.approx(attendu, abs=0.01)


@pytest.mark.parametrize("plan", list(PLANS))
def test_plans_a_jour(cotes, plan):
    # les plans versionnés (plans/) doivent être régénérés après toute modification du modèle :
    # python -m cad.exporter --plans
    versionne = json.loads((RACINE / "plans" / f"{plan}.cotes.json").read_text())
    assert versionne == cotes[plan], "plan périmé : lancer python -m cad.exporter --plans"
    assert "<path" in (RACINE / "plans" / f"{plan}.svg").read_text()


@pytest.mark.parametrize("nom", list(pieces()))
def test_step_a_jour(nom):
    # les STEP versionnés (step/) doivent être régénérés après toute modification : python -m cad.exporter --step
    piece = pieces()[nom]()
    lu = import_step(str(RACINE / "step" / f"{nom}.step"))
    assert lu.volume == pytest.approx(piece.volume, rel=1e-6), "STEP périmé : lancer python -m cad.exporter --step"
    a, b = lu.bounding_box(), piece.bounding_box()
    assert (a.min.X, a.min.Y, a.min.Z, a.max.X, a.max.Y, a.max.Z) == pytest.approx(
        (b.min.X, b.min.Y, b.min.Z, b.max.X, b.max.Y, b.max.Z), abs=1e-3
    )
