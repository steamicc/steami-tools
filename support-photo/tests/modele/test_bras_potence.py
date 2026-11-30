"""Bras (empreinte de la tête), cales, champ et potence assemblée en build123d."""

from dataclasses import replace

import pytest

pytest.importorskip("build123d")

from build123d import Pos  # noqa: E402

from cad import carte, cale, potence, socle, tete  # noqa: E402
from cad.formes import boite, cylindre, ecrou_balaye, oblong  # noqa: E402
from cad.parametres import PARAMS  # noqa: E402
from test_support import VIDE, verifier_equivalence  # noqa: E402

P = PARAMS


@pytest.fixture(scope="module")
def bras():
    return tete.bras(P)


@pytest.fixture(scope="module")
def assemblee():
    return potence.potence(P)


# --- Équivalence avec OpenSCAD -------------------------------------------------------------
def test_bras_equivalent():
    # bout arrondi et ouverture de l'anneau : la facettisation d'OpenSCAD déplace le centre de masse de ~1 µm
    verifier_equivalence(tete.bras_a_plat(P), "gabarit.stl", centre_tolerance=2e-3)


@pytest.mark.parametrize("e", [1, 2, 3, 4, 5])
def test_cale_equivalente(e):
    # presque tout en bords courbes. Les deux cornes de la plaque s'amincissent jusqu'à zéro là où l'ouverture
    # de l'anneau croise le contour du corps : un polygone à 96 côtés et un vrai arc ne s'y croisent pas au
    # même point, d'où ~0,07 mm d'écart sur la boîte en X (le trancheur supprime ces pointes).
    # même raison pour le volume (~0,02 %) et le centre de masse (~8 µm) : plaque toute en courbes.
    verifier_equivalence(cale.cale(replace(P, cale_epaisseur=e)), f"cale-{e}.stl", centre_tolerance=0.01,
                         boite_tolerance=0.1, volume_tolerance=5e-4)


# --- Bras ---------------------------------------------------------------------------------
def test_gabarit_mince():
    b = tete.bras_a_plat(P).bounding_box()
    assert b.min.Z == pytest.approx(0, abs=0.01)
    assert b.max.Z - b.min.Z <= P.plateau_epaisseur + P.plot_hauteur + 1


def test_logement_tete_aux_cotes_mesurees(bras):
    b = bras.bounding_box()
    assert b.max.Y - b.min.Y == pytest.approx(P.tete_largeur + 2 * (P.jeu_tete + P.bord_epaisseur), abs=0.05)
    assert b.min.X == pytest.approx(-(P.tete_rayon + P.jeu_tete + P.bord_epaisseur), abs=0.05)
    # le plot va jusqu'au dos du montant (x_dos = 118,34)
    assert b.max.X >= 118.3


def test_passage_du_cable_ouvert(bras):
    passage = boite(P.x_bord_patte, P.patte_decalage - P.patte_largeur / 2, P.z_appui_tete + 0.01,
                    P.jeu_tete + P.bord_epaisseur, P.patte_largeur, P.bord_hauteur)
    assert (bras & passage).volume < VIDE


def test_cable_descend_sous_la_fenetre(bras):
    colonne = boite(P.x_bord_patte + P.jeu_tete + P.bord_epaisseur + 2, P.patte_decalage - 4, 0, 8, 8, 200)
    assert (bras & colonne).volume < VIDE


def test_trous_de_jonction_traversants(bras):
    for dy in (-P.jonction_entraxe / 2, P.jonction_entraxe / 2):
        assert (bras & cylindre(P.x_trou, P.patte_decalage + dy, 0, 2.25, 200)).volume < VIDE


def test_matiere_autour_des_trous_de_jonction(bras):
    for dy in (-P.jonction_entraxe / 2, P.jonction_entraxe / 2):
        x, y = P.x_trou, P.patte_decalage + dy
        couronne = cylindre(x, y, 0, 5.5, 200) - cylindre(x, y, -1, 3.5, 202)
        assert (bras & couronne).volume > 100


def test_jeu_devant_le_plot(bras):
    jeu = boite(P.x_bord_patte + P.fenetre_patte, P.patte_decalage - P.patte_largeur / 2, P.z_appui_tete + 0.01,
                P.jeu_fenetre - 0.01, P.patte_largeur, P.plot_hauteur + 5)
    assert (bras & jeu).volume < VIDE


def test_trou_de_patte_oblong(bras):
    assert (bras & (Pos(P.x_trou, P.patte_decalage, 0) * oblong(2 * P.reglage_patte, 4.5, 200))).volume < VIDE


def test_jeu_sous_la_partie_epaisse_de_la_patte(bras):
    z = P.z_appui_tete + P.tete_epaisseur - P.patte_epaisseur_fenetre - P.jeu_sous_patte
    dessous = boite(P.x_bord_patte, P.patte_decalage - P.patte_largeur / 2, z, P.fenetre_patte, P.patte_largeur,
                    P.jeu_sous_patte)
    assert (bras & dessous).volume < VIDE


def test_assert_vis():
    with pytest.raises(ValueError, match="vis trop courte"):
        tete.bras(replace(P, vis_longueur=10))


def test_vis_de_14_suffit_grace_au_lamage():
    tete.bras(replace(P, vis_longueur=14))


def test_bord_tient_la_tete_avec_la_cale_max():
    with pytest.raises(ValueError, match="bord trop bas"):
        tete.bras(replace(P, bord_hauteur=6, cale_epaisseur=5))


# --- Cales --------------------------------------------------------------------------------
@pytest.mark.parametrize("e", [1, 2, 3, 4, 5])
def test_cale(e):
    b = cale.cale(replace(P, cale_epaisseur=e)).bounding_box()
    assert b.min.Z == pytest.approx(0, abs=0.01)
    assert b.max.Z - b.min.Z == pytest.approx(e, abs=0.01)


def test_cale_laisse_voir_l_objectif():
    p = replace(P, cale_epaisseur=3)
    assert (cale.cale(p) & cylindre(0, 0, -1, p.anneau_diametre / 2, 50)).volume < VIDE


# --- Potence assemblée --------------------------------------------------------------------
def test_rien_dans_le_champ(assemblee):
    assert (assemblee & potence.champ(P)).volume < VIDE


def test_socle_couvre_le_champ(assemblee):
    b = assemblee.bounding_box()
    assert b.min.X <= -57.5 and b.max.X >= 57.5
    assert b.min.Y <= -75 and b.max.Y >= 75


def test_hauteur(assemblee):
    b = assemblee.bounding_box()
    assert b.min.Z == pytest.approx(-P.socle_epaisseur, abs=0.5)
    assert b.max.Z >= P.z_appui_tete + P.bord_hauteur


def test_ecrous_glissent_jusqu_a_l_axe(assemblee):
    ecrous = Pos(P.x_trou - P.reglage_patte, P.patte_decalage, P.z_ecrou_patte + 0.15) * ecrou_balaye(8.0, P.ecrou_epaisseur)
    for dy in (-P.jonction_entraxe / 2, P.jonction_entraxe / 2):
        ecrous += Pos(P.x_trou, P.patte_decalage + dy, P.z_ecrou_jonction + 0.15) * ecrou_balaye(8.0, P.ecrou_epaisseur)
    assert (assemblee & ecrous).volume < VIDE


def test_pince_et_jacdac_dans_la_potence(assemblee):
    assert (assemblee & carte.pince_j8(P)).volume < VIDE
    assert (assemblee & carte.jacdac_connecteurs(P)).volume < VIDE


def test_vis_avec_cale_max():
    potence.verifier(replace(P, cale_epaisseur=5))


def test_creux_trop_court():
    with pytest.raises(ValueError, match="creux sous la carte trop profond"):
        potence.verifier(replace(P, carte_dessous=20))


@pytest.mark.parametrize("hauteur", [106, 126])
def test_socle_ne_depend_pas_de_la_hauteur(hauteur):
    # une correction de hauteur, de -10 à +10 mm, ne doit changer que le poteau
    a, b = socle.socle(P), socle.socle(replace(P, objectif_carte=hauteur))
    assert ((a - b) + (b - a)).volume < VIDE


# --- Pièces posées à plat pour l'impression (cotes reprises des tests OpenSCAD) ------------
def test_socle_pose_a_plat():
    b = socle.socle_a_plat(P).bounding_box()
    assert (b.min.Z, b.max.Z) == pytest.approx((0, 16), abs=0.01)
    # de -60 (bord côté opposé) à x_dos = 118,34, plus 4 mm derrière le poteau
    assert b.max.X - b.min.X == pytest.approx(60 + 118.34 + 4, abs=0.5)


def test_poteau_pose_a_plat():
    from cad import poteau

    b = poteau.poteau_a_plat(P).bounding_box()
    assert b.min.Z == pytest.approx(0, abs=0.01)
    # du fond de l'empreinte (5 mm sous le dessus du socle) au dessous du bras
    assert b.max.Z == pytest.approx(5 + (116 - 3 + 6.79) - 5, abs=0.01)


def test_support_et_gabarit_carte_poses_a_plat():
    from cad import support

    b = support.support_v1c_a_plat(P).bounding_box()
    assert (b.min.Z, b.max.Z) == pytest.approx((0, 13), abs=0.01)
    g = support.gabarit_carte_a_plat(P).bounding_box()
    assert (g.min.Z, g.max.Z) == pytest.approx((0, 13), abs=0.01)
    # carte 61,1 × 91,7 mm, grand côté sur Y, plus 2 × 6 mm
    assert g.max.X - g.min.X == pytest.approx(61.1 + 12, abs=0.5)
    assert g.max.Y - g.min.Y == pytest.approx(91.7 + 12, abs=0.5)


def test_cale_epaisseur_nulle():
    with pytest.raises(ValueError, match="épaisseur de cale"):
        cale.cale(replace(P, cale_epaisseur=0))
