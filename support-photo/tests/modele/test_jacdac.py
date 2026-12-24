"""Plateau Jacdac : table percée, picots, potelets, et rangement du kit A."""

from itertools import combinations

import pytest

pytest.importorskip("build123d")

from build123d import Pos  # noqa: E402

from cad import carte, jacdac, plateau, socle  # noqa: E402
from cad.formes import boite, cylindre  # noqa: E402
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
    for piece in (jacdac.picot_debout(p), jacdac.potelet_debout(p)):
        bout = p.picot_tige[0] / 2 + p.jeu_tige + p.serrage_tige - p.chanfrein_tige
        couronne = cylindre(0, 0, 0, 3, 0.05) - cylindre(0, 0, 0, bout + 0.05, 0.05)
        assert (piece & couronne).volume < VIDE


def _rayon_trou(p):
    return p.picot_tige[0] / 2 + p.jeu_tige


@pytest.mark.parametrize("piece", ["picot_debout", "potelet_debout"])
def test_tige_fendue_plus_grosse_que_le_trou(piece):
    # au repos, la tige dépasse le trou de la table sur les deux moitiés : elle serre en se refermant
    p = PARAMS
    debout = getattr(jacdac, piece)(p)
    r, z = _rayon_trou(p), p.picot_tige[1] / 2
    anneau = cylindre(0, 0, z, r + p.serrage_tige - 0.02, 0.1) - cylindre(0, 0, z, r + 0.01, 0.1)
    for cote in (1, -1):
        demi = boite(-5, 0 if cote > 0 else -5, -1, 10, 5, 20)
        assert (debout & anneau & demi).volume > 0.01, cote


@pytest.mark.parametrize("piece", ["picot_debout", "potelet_debout"])
def test_fente_traverse_la_tige_et_entame_le_dessus(piece):
    p = PARAMS
    largeur, entame = p.picot_fente
    assert largeur >= 0.6  # imprimable
    assert largeur > 2 * p.serrage_tige  # les deux moitiés se referment avant de se toucher
    fente = boite(-5, -largeur / 2 + 0.05, 0, 10, largeur - 0.1, p.picot_tige[1] + entame - 0.05)
    assert (getattr(jacdac, piece)(p) & fente).volume < VIDE


@pytest.mark.parametrize("piece", ["picot_a_plat", "potelet_a_plat"])
def test_couche_sur_un_meplat(piece):
    # imprimé couché, axe selon X : tige, corps et bout reposent sur le plateau d'impression
    p = PARAMS
    objet = getattr(jacdac, piece)(p)
    b = objet.bounding_box()
    assert b.size.X > 2 * b.size.Z
    pied = boite(b.min.X - 1, -10, 0, b.size.X + 2, 20, 0.05)
    contact = objet & pied
    cb = contact.bounding_box()
    assert cb.min.X == pytest.approx(b.min.X, abs=1)  # dès le bout de la tige
    assert cb.max.X > b.max.X - 1.5  # jusqu'au bout du téton ou de la tête
    for x in [b.min.X + 1, (b.min.X + b.max.X) / 2, b.max.X - 1.5]:
        tranche = boite(x - 0.25, -10, 0, 0.5, 20, 0.05)
        assert (objet & tranche).volume > 0.5 * 0.05 * 0.5, x


def test_le_teton_passe_dans_le_trou_ec30():
    # le méplat et la fente ne grossissent pas le téton : il passe dans le trou de 3,1 mm
    p = PARAMS
    debout = jacdac.picot_debout(p)
    z = p.picot_tige[1] + p.picot_collerette[1]
    autour = cylindre(0, 0, z + 0.01, 5, p.picot_teton[1]) - cylindre(0, 0, z, 3.1 / 2 - 0.05, 10)
    assert (debout & autour).volume < VIDE
    assert debout.bounding_box().max.Z == pytest.approx(z + p.picot_teton[1], abs=1e-3)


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
