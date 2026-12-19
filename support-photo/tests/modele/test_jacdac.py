"""Plateau Jacdac : table percée, picots, potelets, et rangement du kit A."""

from itertools import combinations

import pytest

pytest.importorskip("build123d")

from build123d import Pos  # noqa: E402

from cad import carte, jacdac, plateau, socle  # noqa: E402
from cad.formes import cylindre  # noqa: E402
from cad.parametres import PARAMS  # noqa: E402
from outils_stl import VIDE  # noqa: E402

PAS = Pos(0, 0, PARAMS.support_epaisseur)
DECALAGES = [(0.15, 0), (-0.15, 0), (0, 0.15), (0, -0.15)]


@pytest.fixture(scope="module")
def table():
    return jacdac.plateau_jacdac(PARAMS)


@pytest.fixture(scope="module")
def le_socle():
    return socle.socle(PARAMS)


@pytest.mark.parametrize("piece", ["plateau_jacdac_a_plat", "picot_a_plat", "potelet_a_plat", "eprouvette_trous_a_plat"])
def test_un_seul_morceau_pose_a_plat(piece):
    objet = getattr(jacdac, piece)(PARAMS)
    assert len(objet.solids()) == 1
    assert objet.bounding_box().min.Z == pytest.approx(0, abs=1e-6)


def test_meme_gabarit_que_le_plateau_de_carte(table):
    b = table.bounding_box()
    (x0, y0), (x1, y1) = plateau.gabarit(PARAMS)
    assert (b.min.X, b.min.Y, b.min.Z) == pytest.approx((x0, y0, -13), abs=1e-3)
    assert (b.max.X, b.max.Y, b.max.Z) == pytest.approx((x1, y1, 0), abs=1e-3)


def test_pose_sur_le_socle(table, le_socle):
    assert (le_socle & table).volume < VIDE


@pytest.mark.parametrize("dx, dy", DECALAGES)
def test_cale_sur_le_socle(table, le_socle, dx, dy):
    assert (le_socle & (Pos(dx, dy, 0) * table)).volume > VIDE


@pytest.mark.parametrize(
    "dessous",
    [plateau.plateau_carte, carte.carte_enveloppe, carte.jacdac_connecteurs, carte.fiche_usb],
    ids=["plateau", "carte", "jacdac", "usb"],
)
def test_au_dessus_d_une_carte_cablee(table, dessous):
    p = PARAMS if dessous is plateau.plateau_carte else plateau.params_plateau(PARAMS)
    assert (dessous(p) & (PAS * table)).volume < VIDE


@pytest.mark.parametrize("dx, dy", DECALAGES)
def test_cale_sur_la_pile(table, dx, dy):
    assert (plateau.pions_de_pile(PARAMS) & (Pos(dx, dy, 0) * PAS * table)).volume > VIDE


def test_les_120_trous_sont_libres(table):
    p = PARAMS
    tiges = [cylindre(*jacdac.trou(p, c, r), -p.table_epaisseur, p.picot_tige[0] / 2, p.table_epaisseur)
             for c in range(p.grille[0]) for r in range(p.grille[1])]
    assert len(tiges) == 120
    assert sum((table & t).volume for t in tiges) < VIDE


def _cone(p, x, y, z):
    """Témoin de 0,3 mm autour d'un trou de tige, à son entrée."""
    return cylindre(x, y, z, p.picot_tige[0] / 2 + p.jeu_tige + 0.3, 0.05)


def test_entrees_des_tiges_chanfreinees(table):
    # la table et l'éprouvette s'impriment entrée des tiges sur le plateau : le chanfrein absorbe le pied d'éléphant
    p = PARAMS
    assert (table & _cone(p, *jacdac.trou(p, 4, 5), -0.05)).volume < VIDE
    assert (jacdac.eprouvette_trous_a_plat(p) & _cone(p, 20, 12, 0)).volume < VIDE
    for piece in (jacdac.picot_a_plat(p), jacdac.potelet_a_plat(p)):
        couronne = cylindre(0, 0, 0, 3, 0.05) - cylindre(0, 0, 0, p.picot_tige[0] / 2 - 0.3, 0.05)
        assert (piece & couronne).volume < VIDE


def test_picot_dans_l_ec30():
    p = PARAMS
    assert p.grille_pas == 10
    assert p.picot_teton[0] < 3.1  # trou de fixation EC30
    assert p.picot_collerette[0] <= 5  # anneau libre de composants autour du trou
    assert p.picot_tige[1] <= p.table_epaisseur  # ne dépasse pas sous la table


def test_module_cable_sur_ses_picots(table):
    # module 2 × 2, trous en (3, 3) et (5, 5), connecteurs branchés des deux côtés
    p = PARAMS
    module = jacdac.module(p, (2, 2), 3, 3, cables=True)
    assert (table & module).volume < VIDE
    for c, r in [(3, 3), (5, 5), (7, 4), (6, 3), (6, 5)]:  # ses picots, puis ceux de modules voisins
        assert (jacdac.picot(p, c, r) & module).volume < VIDE, (c, r)
    # un picot dans l'axe du connecteur le bloquerait : c'est pourquoi ils sont amovibles
    assert (jacdac.picot(p, 6, 4) & module).volume > 1


def test_rangement_du_kit_a():
    p = PARAMS
    assert sorted(nom for nom, _, _ in jacdac.RANGEMENT_KIT_A) == [
        "aimant", "anneau", "bouton carré", "bouton carré", "bouton rotatif", "curseur", "lumière"]
    poses = []
    for nom, c, r in jacdac.RANGEMENT_KIT_A:
        w, h = jacdac.MODULES[nom]
        assert c + w < p.grille[0] and r + h < 10, f"{nom} hors de la grille ou sur les rangées des câbles"
        poses.append(jacdac.module(p, (w, h), c, r))
    for a, b in combinations(poses, 2):
        assert (a & b).volume < VIDE
