"""Paramètres du modèle build123d : grandeurs dérivées (valeurs relevées sur l'ancien modèle OpenSCAD)."""

from dataclasses import replace

import pytest

from cad.parametres import PARAMS


def test_derivees():
    # valeurs relevées dans un rendu OpenSCAD du même modèle
    p = PARAMS
    assert p.socle_xy == pytest.approx((120, 158))
    assert p.carte_centre == pytest.approx((-0.01, -15.2119), abs=1e-4)
    assert p.logement[0] == pytest.approx((-61, -48.16), abs=0.01)
    assert p.logement[1] == pytest.approx((44, 80), abs=0.01)
    assert p.pions[0] == pytest.approx((5, -45.66), abs=0.01)
    assert p.pions[1] == pytest.approx((-50, -45.66), abs=0.01)
    assert p.x_montant == pytest.approx(96.86, abs=0.01)
    assert p.z_creux == pytest.approx(11)


def test_variante():
    # une variante recalcule les grandeurs dérivées
    assert replace(PARAMS, socle_epaisseur=20).z_tete_vis_pied == pytest.approx(-14)
