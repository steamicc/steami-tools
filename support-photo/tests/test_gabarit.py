"""Gabarit d'essai : empreinte de la tête et plot de la patte, posés à plat."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

from openscad import ErreurOpenSCAD, bbox, rendre  # noqa: E402

PLATEAU_EPAISSEUR = 5
PATTE_HAUTEUR_PLOT = 17.08 - 7.48  # tete_epaisseur - patte_epaisseur (pied à coulisse, 2026-11-30)
TETE_LARGEUR = 49.76
TETE_RAYON = TETE_LARGEUR / 2  # objectif au centre du bout arrondi
JEU_TETE = 0.5
BORD_EPAISSEUR = 2.4


@pytest.fixture(scope="module")
def boite():
    return bbox(rendre("gabarit"))


def test_gabarit_se_rend(boite):
    assert boite is not None


def test_gabarit_couvre_la_tete(boite):
    (xmin, ymin, _), (xmax, ymax, _) = boite
    assert xmin <= -(TETE_RAYON + JEU_TETE) and xmax >= 118.3
    assert ymin <= -(TETE_LARGEUR / 2 + JEU_TETE) and ymax >= TETE_LARGEUR / 2 + JEU_TETE


def test_logement_tete_aux_cotes_mesurees(boite):
    # bords de 2,4 mm autour du corps mesuré, avec 0,5 mm de jeu
    (xmin, ymin, _), (_, ymax, _) = boite
    assert ymax - ymin == pytest.approx(TETE_LARGEUR + 2 * (JEU_TETE + BORD_EPAISSEUR), abs=0.05)
    assert xmin == pytest.approx(-(TETE_RAYON + JEU_TETE + BORD_EPAISSEUR), abs=0.05)


def test_gabarit_mince(boite):
    (_, _, zmin), (_, _, zmax) = boite
    assert zmin == pytest.approx(0, abs=0.01)
    assert zmax - zmin <= PLATEAU_EPAISSEUR + PATTE_HAUTEUR_PLOT + 1


def test_assert_vis():
    with pytest.raises(ErreurOpenSCAD, match="vis trop courte"):
        rendre("gabarit", vis_longueur=10)


def test_vis_de_14_suffit_grace_au_lamage():
    # la tête de vis descend de 4,5 mm dans le lamage : elle ne serre que 3 mm de patte
    rendre("gabarit", vis_longueur=14)


def test_passage_du_cable_ouvert():
    # rien ne doit rester dans le bord au droit de la patte, au-dessus de la face d'appui
    from openscad import est_vide

    assert est_vide("controle_cable")


def test_cable_descend_sous_la_fenetre():
    # le câble sort de la fenêtre de la patte vers le bas : le pont du plateau doit être percé
    from openscad import est_vide

    assert est_vide("controle_cable_bas")


def test_trous_de_jonction_traversants():
    # les deux vis M5 qui fixent le bras au montant traversent le plot de part en part
    from openscad import est_vide

    assert est_vide("controle_jonction")


def test_matiere_autour_des_trous_de_jonction():
    # le plot doit entourer chaque vis de jonction (couronne Ø 7 à Ø 11)
    from openscad import bbox, rendre

    (xmin, ymin, _), (xmax, ymax, _) = bbox(rendre("controle_jonction_matiere"))
    assert ymax - ymin >= 30 + 11 - 0.5  # entraxe 30 : les deux couronnes sont présentes


def test_jeu_devant_le_plot():
    # 1,5 mm libres au-delà de la partie épaisse de la patte, au-dessus du plateau
    from openscad import est_vide

    assert est_vide("controle_fenetre")


def test_trou_de_patte_oblong():
    # la vis de la patte peut se décaler de ±1,5 mm selon X
    from openscad import est_vide

    assert est_vide("controle_trou_patte")


def test_jeu_sous_la_partie_epaisse_de_la_patte():
    # sans cale, la partie épaisse de la patte (16,84 mm) passe à 0,24 mm du plateau :
    # le plateau est creusé pour lui laisser au moins 1 mm
    from openscad import est_vide

    assert est_vide("controle_dessous_patte")
