"""Potence complète : socle, poteau (semelle + montant) et bras (empreinte de la tête)."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

from openscad import ErreurOpenSCAD, bbox, est_vide, facettes, rendre  # noqa: E402

PROFONDEUR_SOCLE = 16  # socle_epaisseur : 3 mm de fond sous le support de 13 mm
SUPPORT_EPAISSEUR = 13
Z_APPUI_TETE = 116 - 3 + 6.79  # objectif_carte - marge_cale + anneau_saillie (V1c posée : circuit à ~4 mm de la table)
BORD_HAUTEUR = 6
EMPREINTE = 5  # empreinte_profondeur : la semelle du poteau s'y emboîte


@pytest.fixture(scope="module")
def potence():
    return bbox(rendre("potence"))


def test_potence_se_rend(potence):
    assert potence is not None


def test_socle_couvre_le_champ(potence):
    # capteur_rotation = 90 : le grand côté du champ suit Y
    (xmin, ymin, _), (xmax, ymax, _) = potence
    assert xmin <= -57.5 and xmax >= 57.5
    assert ymin <= -75 and ymax >= 75


def test_hauteur(potence):
    (_, _, zmin), (_, _, zmax) = potence
    assert zmin == pytest.approx(-PROFONDEUR_SOCLE, abs=0.5)
    assert zmax >= Z_APPUI_TETE + BORD_HAUTEUR


def test_rien_dans_le_champ():
    assert est_vide("controle_champ")


def test_capteur_tourne_met_le_montant_dans_le_champ():
    # caméra tournée de 90° : le grand côté du champ suit l'axe de la tête et atteint le montant ;
    # avec la tête réelle (100 mm), il faudrait un bras plus long : l'assertion le signale
    with pytest.raises(ErreurOpenSCAD, match="montant ou renforts dans le champ"):
        rendre("potence", capteur_rotation=0)


def test_creux_trop_court():
    with pytest.raises(ErreurOpenSCAD, match="Assertion"):
        rendre("potence", carte_dessous=20)


def test_socle_pose_a_plat():
    (xmin, _, zmin), (xmax, _, zmax) = bbox(rendre("socle"))
    assert zmin == pytest.approx(0, abs=0.01)
    assert zmax == pytest.approx(PROFONDEUR_SOCLE, abs=0.01)
    # de -60 (bord côté opposé) à x_dos = 118,34, plus 4 mm derrière le poteau
    assert xmax - xmin == pytest.approx(60 + 118.34 + 4, abs=0.5)


def test_poteau_pose_a_plat():
    (_, _, zmin), (_, _, zmax) = bbox(rendre("poteau"))
    assert zmin == pytest.approx(0, abs=0.01)
    # du fond de l'empreinte (5 mm sous le dessus du socle) au dessous du bras
    assert zmax == pytest.approx(EMPREINTE + Z_APPUI_TETE - 5, abs=0.5)


@pytest.mark.parametrize("hauteur", [106, 126])
def test_socle_ne_depend_pas_de_la_hauteur(hauteur):
    # une correction de hauteur, de -10 à +10 mm, ne doit changer que le poteau
    assert facettes(rendre("socle")) == facettes(rendre("socle", objectif_carte=hauteur))


def test_semelle_dans_l_empreinte():
    assert est_vide("controle_semelle")


@pytest.mark.parametrize("decalage", [[0.3, 0], [-0.3, 0], [0, 0.3], [0, -0.3]])
def test_semelle_sans_jeu_excessif(decalage):
    # décalé de 0,3 mm dans n'importe quelle direction, le poteau touche le socle
    assert not est_vide("controle_jeu_semelle", decalage_controle=decalage)


def test_bras_pose_a_plat():
    (_, _, zmin), _ = bbox(rendre("bras"))
    assert zmin == pytest.approx(0, abs=0.01)


def test_gabarit_carte():
    # essai de la cuvette seule : toute l'épaisseur du support, 6 mm autour de la carte
    (xmin, ymin, zmin), (xmax, ymax, zmax) = bbox(rendre("gabarit_carte"))
    assert zmin == pytest.approx(0, abs=0.01)
    assert zmax == pytest.approx(SUPPORT_EPAISSEUR, abs=0.01)
    # carte 61,1 × 91,7 mm, grand côté sur Y (capteur_rotation = 90), plus 2 × 6 mm
    assert xmax - xmin == pytest.approx(61.1 + 12, abs=0.5)
    assert ymax - ymin == pytest.approx(91.7 + 12, abs=0.5)


def test_ecrous_glissent_jusqu_a_l_axe():
    # un écrou M5 (8 mm sur plats, plats face à ±Y) poussé dans chaque fente
    # depuis le bout ouvert doit atteindre l'axe de sa vis
    assert est_vide("controle_ecrous")


def test_vis_de_patte_ne_bute_pas_sur_le_montant():
    assert est_vide("controle_vis_patte")


def test_bord_tient_la_tete_avec_la_cale_max():
    with pytest.raises(ErreurOpenSCAD, match="Assertion"):
        rendre("gabarit", bord_hauteur=6, cale_epaisseur=5)


def test_place_des_connecteurs_grove():
    # V1b : les deux connecteurs Grove, sous la carte et au bord, ne doivent pas reposer sur le rebord
    assert est_vide("controle_grove")


def test_passage_usb_sous_le_circuit():
    # la fiche USB-C est branchée sous le circuit : le passage descend jusqu'à 6,5 mm sous le dessus
    assert est_vide("controle_usb")


def test_ecrous_du_pied_glissent_jusqu_a_l_axe():
    # écrou M5 (8 mm sur plats) poussé dans sa fente depuis la face latérale du poteau
    assert est_vide("controle_ecrous_pied")


def test_vis_du_pied_passent():
    # Ø 4,5 du dessous du socle jusqu'au bout de la vis M5 × 25
    assert est_vide("controle_vis_pied")


def test_tetes_de_vis_sous_le_socle():
    # têtes Ø 9 dans les lamages : le socle reste à plat sur la table
    assert est_vide("controle_tete_vis_pied")


def test_vis_du_pied_trop_courte():
    with pytest.raises(ErreurOpenSCAD, match="vis du pied trop courte"):
        rendre("socle", vis_pied_longueur=10)


def test_semelle_chanfreinee():
    # le premier couche s'écrase (pied d'éléphant) : un chanfrein évite qu'il bloque la semelle dans l'empreinte
    assert est_vide("controle_chanfrein_semelle")


def test_pince_sur_j8():
    # pince pogo de la ST-Link fermée sur J8, carte posée : ne touche ni le socle, ni le poteau, ni le bras
    assert est_vide("controle_pince")


def test_connecteurs_jacdac():
    # câble Jacdac branché sur J5 et J6, carte posée : le connecteur ne touche aucune pièce
    assert est_vide("controle_jacdac")


def test_fil_de_batterie_trop_court():
    # le fil (13 cm) sort sous la carte côté connecteur micro:bit : le tunnel doit partir de ce bout
    with pytest.raises(ErreurOpenSCAD, match="fil de batterie"):
        rendre("socle", batterie_position=[58, 30])


def test_support_pose_dans_le_logement():
    # support V1c posé sur ses pions : il ne touche ni le socle ni les pions
    assert est_vide("controle_support")


@pytest.mark.parametrize("decalage", [[0.15, 0], [-0.15, 0], [0, 0.15], [0, -0.15]])
def test_support_cale(decalage):
    # décalé de 0,15 mm dans n'importe quelle direction, le support touche une paroi ou un pion (jeu de 0,1 mm)
    assert not est_vide("controle_jeu_support", decalage_controle=decalage)


def test_support_pose_a_plat():
    (_, _, zmin), (_, _, zmax) = bbox(rendre("support_v1c"))
    assert zmin == pytest.approx(0, abs=0.01)
    assert zmax == pytest.approx(SUPPORT_EPAISSEUR, abs=0.01)


def test_poteau_inchange():
    # le socle s'épaissit vers le bas : le poteau déjà imprimé reste bon
    versionne = Path(__file__).resolve().parents[1] / "stl" / "poteau.stl"
    assert facettes(rendre("poteau")) == facettes(versionne)


def test_vis_du_pied_trop_longue_pour_le_trou():
    with pytest.raises(ErreurOpenSCAD, match="trou du pied trop court"):
        rendre("poteau", vis_pied_longueur=30)


def test_fil_de_batterie_passe():
    # le tunnel du fil est continu du creux sous la carte à la poche, à travers support et socle
    assert est_vide("controle_tunnel")


def test_reperes_dans_l_image():
    # boussole et niveau doivent rester dans l'image réelle (cale nominale de 3 mm)
    with pytest.raises(ErreurOpenSCAD, match="repère hors de l'image"):
        rendre("socle", boussole=30)


def test_reperes_hors_du_logement():
    # leurs creux ne doivent pas mordre sur le logement du support
    with pytest.raises(ErreurOpenSCAD, match="repère sur le logement"):
        rendre("socle", jeu_repere=1)


def test_creux_des_reperes():
    # boussole Ø 20 et niveau 32 × 7 posés dans leurs creux : ils ne touchent pas le socle
    assert est_vide("controle_reperes")


def test_vis_loin_du_magnetometre():
    # aucune vis métallique à moins de 60 mm du magnétomètre (U9) : il fausserait la calibration
    with pytest.raises(ErreurOpenSCAD, match="vis trop près du magnétomètre"):
        rendre("socle", pied_vis_recul=[-40, 6.5])


def test_reperes_affleurent():
    # boussole et niveau ne dépassent pas du dessus du socle : l'image est jugée à z = 0
    assert est_vide("controle_reperes_saillie")
