"""Plateau de rangement d'une carte : sur le banc, puis dans la pile."""

from dataclasses import replace

import pytest

pytest.importorskip("build123d")

from build123d import Kind, Pos, Rot, offset  # noqa: E402

from cad import carte, plateau, socle, support  # noqa: E402
from cad.formes import boite, plaque  # noqa: E402
from cad.parametres import PARAMS  # noqa: E402
from outils_stl import VIDE  # noqa: E402


@pytest.fixture(scope="module")
def le_plateau():
    return plateau.plateau_carte(PARAMS)


@pytest.fixture(scope="module")
def le_socle():
    return socle.socle(PARAMS)


# --- Seul et sur le banc -------------------------------------------------------------------
def test_un_seul_morceau(le_plateau):
    assert len(le_plateau.solids()) == 1


def test_encombrement(le_plateau):
    # même gabarit que le support du banc : la carte garde sa place sous la caméra
    b, s = le_plateau.bounding_box(), support.support_v1c(PARAMS).bounding_box()
    for axe in "XYZ":
        assert getattr(b.min, axe) == pytest.approx(getattr(s.min, axe), abs=1e-3)
    assert (b.max.X, b.max.Y) == pytest.approx((s.max.X, s.max.Y), abs=1e-3)
    assert b.max.Z == pytest.approx(PARAMS.pion[1], abs=1e-3)  # les pions de pile dépassent du dessus


def test_pose_sur_le_socle(le_plateau, le_socle):
    assert (le_socle & le_plateau).volume < VIDE


@pytest.mark.parametrize("dx, dy", [(0.15, 0), (-0.15, 0), (0, 0.15), (0, -0.15)])
def test_cale_sur_le_socle(le_plateau, le_socle, dx, dy):
    assert (le_socle & (Pos(dx, dy, 0) * le_plateau)).volume > VIDE


@pytest.mark.parametrize(
    "volume",
    [
        lambda p: carte.jacdac_connecteurs(plateau.params_plateau(p)),  # J5 seulement
        carte.fiche_usb,
        lambda p: Pos(0, 0, -1.6) * carte.fiche_usb(p),  # fiche partant du dessous du circuit
        support.batterie_tunnel,
        lambda p: carte.carte_enveloppe(p),
    ],
    ids=["jacdac", "usb", "usb basse", "fil de batterie", "carte"],
)
def test_carte_et_cables_libres(le_plateau, volume):
    assert (le_plateau & volume(PARAMS)).volume < VIDE


def test_carte_appuyee(le_plateau):
    # baissée de 0,1 mm, la carte touche le rebord : c'est bien lui qui la porte
    assert (le_plateau & (Pos(0, 0, -0.1) * carte.carte_enveloppe(PARAMS))).volume > 1


def test_ouvert_sous_la_carte(le_plateau):
    p = PARAMS
    face = offset(carte.carte_face(p), -p.rebord - 0.1, kind=Kind.ARC)
    dessous = carte.repere_carte(p, plaque(face, -p.support_epaisseur, p.support_epaisseur - p.pcb_epaisseur))
    # rien n'y dépasse : un bossage sous la carte s'imprimerait dans le vide et toucherait la carte du dessous
    assert (le_plateau & dessous).volume < VIDE


def test_connecteur_moins_enfonce(le_plateau):
    # 4 mm de recouvrement est une estimation : avec 2,5 mm, le connecteur passe encore
    p = replace(PARAMS, jacdac_recouvrement=2.5)
    assert (le_plateau & carte.jacdac_connecteurs(plateau.params_plateau(p))).volume < VIDE


def test_connecteur_retirable_a_plat(le_plateau):
    # carte en place, le connecteur et son manchon reculent jusqu'à quitter la carte, sans basculer
    p = PARAMS
    _, largeur, epaisseur = p.jacdac
    for recouvrement in (5.5, p.jacdac_recouvrement, 0):  # 5,5 mm : fond du connecteur (plan jacdac-ddk)
        connecteur = boite(-recouvrement, -largeur / 2, -p.pcb_epaisseur - epaisseur, p.jacdac_manchon, largeur,
                           p.pcb_epaisseur + 2 * epaisseur)
        place = carte.repere_carte(p, carte.repere_jacdac(p, p.jacdac_gerber[1], connecteur))
        assert (le_plateau & place).volume < VIDE


def test_passage_jacdac_a_la_largeur_du_cable(le_plateau):
    p = PARAMS
    e, x0 = p.support_epaisseur, plateau.gabarit(p)[0][0]
    y = p.carte_point(p.jacdac_gerber[1])[1]
    # le câble plat passe, au milieu du circuit, dans ce plateau et sous celui du dessus, avec du jeu
    largeur, epaisseur = p.jacdac_cable[0] + 0.8, p.jacdac_cable[1] + 1
    cable = boite(x0 - 5, y - largeur / 2, -(p.pcb_epaisseur + epaisseur) / 2, 25, largeur, epaisseur)
    assert (le_plateau & cable).volume < VIDE
    assert ((Pos(0, 0, e) * le_plateau) & cable).volume < VIDE
    # de part et d'autre, la traverse est pleine sur toute la hauteur
    for y0 in (y - 5.7, y + 2.8):
        temoin = boite(x0, y0, -e, 9.5, 2.9, e)
        assert (le_plateau & temoin).volume == pytest.approx(temoin.volume, abs=0.01)
    # sous le câble aussi, sur 9 mm de haut
    temoin = boite(x0, y - 2.7, 1 - e, 9.5, 5.4, 9)
    assert (le_plateau & temoin).volume == pytest.approx(temoin.volume, abs=0.01)


def test_jacdac_cote_bord_libre_du_banc():
    # J5 donne sur le côté -X, ouvert sur le banc ; J6 fait face à la paroi du socle et au poteau
    ergot, = plateau.params_plateau(PARAMS).jacdac_gerber
    assert PARAMS.carte_point(ergot)[0] < 0


def test_plein_du_cote_de_j6_et_de_j8(le_plateau):
    # ni rainure pour la pince SWD, ni logement pour le connecteur de J6 (demande de l'utilisateur)
    for x, (_, y) in ((32.5, PARAMS.carte_point(PARAMS.jacdac_gerber[0])), (-48, PARAMS.carte_point(PARAMS.j8_gerber))):
        temoin = boite(x, y - 3, -PARAMS.support_epaisseur, 10, 6, PARAMS.support_epaisseur)
        assert (le_plateau & temoin).volume == pytest.approx(temoin.volume, abs=0.01)


def rebord_ideal(y0, y1):
    """Anneau où le circuit devrait reposer, juste sous lui, entre deux ordonnées du repère Gerber."""
    p = PARAMS
    plein = plateau.contour_sans_fentes(p)
    anneau = plaque(plein - offset(plein, -p.rebord, kind=Kind.ARC), -p.pcb_epaisseur - 0.3, 0.2)
    return anneau & boite(-50, y0, -5, 100, y1 - y0, 5)


def test_rebord_continu_sous_j6(le_plateau):
    ideal = carte.repere_carte(PARAMS, rebord_ideal(-6, 6) & boite(0, -50, -5, 50, 100, 5))
    assert (le_plateau & ideal).volume == pytest.approx(ideal.volume, rel=0.01)


def test_rebord_le_long_de_j3_et_j4(le_plateau):
    # seule la place de J3 et J4, avec leur jeu, est prise sur le rebord : pas de poche Grove, propre à la V1b
    ideal = carte.repere_carte(PARAMS, rebord_ideal(-21, -6))
    assert (le_plateau & ideal).volume > 0.75 * ideal.volume


def test_pas_de_languette_autour_de_j6(le_plateau):
    # les fentes du circuit, de part et d'autre de l'ergot, n'ont que 2 mm : rien ne doit y entrer
    p = PARAMS
    x1 = p.carte_bbox[1][0]
    y = p.carte_point(p.jacdac_gerber[0])[1]
    assert (le_plateau & boite(x1 - 6.5, y - 5.5, -p.pcb_epaisseur, 6, 11, 30)).volume < VIDE
    # ni sous les fentes, en deçà du rebord
    assert (le_plateau & boite(x1 - 9, y - 5.5, -20, 9 - p.rebord - 0.8, 11, 30)).volume < VIDE


def test_connecteurs_j3_et_j4_libres(le_plateau):
    # connecteurs du dessous de la V1c, à environ 2,5 mm du bord : le rebord ne doit pas les toucher
    assert (le_plateau & carte.connecteurs_j3_j4(PARAMS, jeu=PARAMS.jeu_j3_j4 - 0.05)).volume < VIDE


def test_pas_de_toit_en_porte_a_faux(le_plateau):
    # au niveau du rebord, aucune face horizontale tournée vers le bas : elle s'imprimerait dans le vide
    toits = [f for f in le_plateau.faces()
             if abs(f.center().Z + PARAMS.pcb_epaisseur) < 1e-3 and f.normal_at().Z < -0.99]
    assert sum(f.area for f in toits) < 1


def test_bords_lateraux_pleins(le_plateau):
    # entre Jacdac et les pions de pile, les deux bords sont droits, sans encoche
    e = PARAMS.support_epaisseur
    (x0, _), (x1, _) = plateau.gabarit(PARAMS)
    for temoin in (boite(x0, 25, -e, 5, 40, e), boite(x1 - 5, 25, -e, 5, 40, e)):
        assert (le_plateau & temoin).volume == pytest.approx(temoin.volume, abs=0.01)


# --- Pile ----------------------------------------------------------------------------------
PAS = Pos(0, 0, PARAMS.support_epaisseur)


@pytest.fixture(scope="module")
def charge():
    """Carte posée dans son plateau, câbles USB-C et Jacdac branchés."""
    return [f(plateau.params_plateau(PARAMS)) for f in (carte.carte_enveloppe, carte.jacdac_connecteurs, carte.fiche_usb)]


def test_pile_sans_collision(le_plateau, charge):
    for a in [le_plateau, *charge]:
        for b in [le_plateau, *charge]:
            assert (a & (PAS * b)).volume < VIDE


@pytest.mark.parametrize("dx, dy", [(0.15, 0), (-0.15, 0), (0, 0.15), (0, -0.15)])
def test_pile_calee(le_plateau, dx, dy):
    assert (plateau.pions_de_pile(PARAMS) & (Pos(dx, dy, 0) * PAS * le_plateau)).volume > VIDE


def test_pile_a_l_envers_impossible(le_plateau):
    # tourné d'un demi-tour sur son encombrement, le plateau du dessus porte sur les pions
    b = le_plateau.bounding_box()
    cx, cy = (b.min.X + b.max.X) / 2, (b.min.Y + b.max.Y) / 2
    tourne = PAS * Pos(cx, cy, 0) * Rot(0, 0, 180) * Pos(-cx, -cy, 0) * le_plateau
    assert (plateau.pions_de_pile(PARAMS) & tourne).volume > 1


def test_pions_de_pile_hors_de_la_carte(charge):
    for volume in charge:
        assert (plateau.pions_de_pile(PARAMS) & volume).volume < VIDE


def test_eprouvette_jacdac(le_plateau):
    eprouvette = Pos(0, 0, -PARAMS.support_epaisseur) * plateau.eprouvette_jacdac_a_plat(PARAMS)
    assert len(eprouvette.solids()) == 1
    assert (eprouvette - le_plateau).volume < VIDE
    assert (eprouvette & carte.jacdac_connecteurs(plateau.params_plateau(PARAMS))).volume < VIDE
    assert eprouvette.bounding_box().min.X == pytest.approx(le_plateau.bounding_box().min.X, abs=1e-3)


def test_a_plat():
    assert plateau.plateau_carte_a_plat(PARAMS).bounding_box().min.Z == pytest.approx(0, abs=1e-6)
