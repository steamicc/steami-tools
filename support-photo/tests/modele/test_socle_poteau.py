"""Socle commun et poteau en build123d : équivalents aux STL OpenSCAD, contrôles et assertions."""

from dataclasses import replace

import pytest

pytest.importorskip("build123d")

from build123d import Pos  # noqa: E402

from cad import carte, poteau, socle, support  # noqa: E402
from cad.formes import boite, cylindre, ecrou_balaye, oblong  # noqa: E402
from cad.parametres import PARAMS  # noqa: E402
from test_support import VIDE, verifier_equivalence  # noqa: E402


@pytest.fixture(scope="module")
def le_socle():
    return socle.socle(PARAMS)


@pytest.fixture(scope="module")
def le_poteau():
    return poteau.poteau(PARAMS)


@pytest.fixture(scope="module")
def le_support():
    return support.support_v1c(PARAMS)


# --- Équivalence avec OpenSCAD -------------------------------------------------------------
def test_socle_equivalent():
    verifier_equivalence(socle.socle_a_plat(PARAMS), "socle.stl")


def test_poteau_equivalent():
    verifier_equivalence(poteau.poteau_a_plat(PARAMS), "poteau.stl")


# --- Support dans son logement -------------------------------------------------------------
def test_support_pose_dans_le_logement(le_socle, le_support):
    assert (le_socle & le_support).volume < VIDE


@pytest.mark.parametrize("dx, dy", [(0.15, 0), (-0.15, 0), (0, 0.15), (0, -0.15)])
def test_support_cale(le_socle, le_support, dx, dy):
    # décalé de 0,15 mm, le support touche une paroi ou un pion (jeu de 0,1 mm)
    assert (le_socle & (Pos(dx, dy, 0) * le_support)).volume > VIDE


def test_fil_de_batterie_passe(le_socle, le_support):
    assert ((le_socle + le_support) & support.batterie_tunnel(PARAMS)).volume < VIDE


def test_place_usb_et_grove(le_socle):
    assert (le_socle & carte.fiche_usb(PARAMS)).volume < VIDE
    assert (le_socle & carte.connecteurs_grove(PARAMS)).volume < VIDE


# --- Repères -----------------------------------------------------------------------------
def test_creux_des_reperes(le_socle):
    assert (le_socle & socle.reperes_poses(PARAMS)).volume < VIDE


def test_reperes_affleurent():
    # boussole et niveau posés au fond de leurs creux ne dépassent pas du dessus du socle
    assert socle.reperes_poses(PARAMS).bounding_box().max.Z <= 0.01
    # contrôle : avec des creux de 2 mm, ils dépasseraient
    assert socle.reperes_poses(replace(PARAMS, reperes_profondeur_choisie=(2, 2))).bounding_box().max.Z > 1


def test_reperes_dans_l_image():
    with pytest.raises(ValueError, match="repère hors de l'image"):
        socle.socle(replace(PARAMS, boussole=30))


def test_reperes_hors_du_logement():
    with pytest.raises(ValueError, match="repère sur le logement"):
        socle.socle(replace(PARAMS, jeu_repere=1))


# --- Poteau dans le socle -----------------------------------------------------------------
def test_semelle_dans_l_empreinte(le_socle, le_poteau):
    assert (le_socle & le_poteau).volume < VIDE


@pytest.mark.parametrize("dx, dy", [(0.3, 0), (-0.3, 0), (0, 0.3), (0, -0.3)])
def test_semelle_sans_jeu_excessif(le_socle, le_poteau, dx, dy):
    assert (le_socle & (Pos(dx, dy, 0) * le_poteau)).volume > VIDE


def test_ecrous_du_pied_glissent_jusqu_a_l_axe(le_poteau):
    p = PARAMS
    for x, y in p.pied_vis:
        angle = 90 if y > p.patte_decalage else -90
        ecrou = Pos(x, y, p.z_ecrou_pied + 0.15) * ecrou_balaye(8.0, p.ecrou_epaisseur, angle)
        assert (le_poteau & ecrou).volume < VIDE


def test_vis_du_pied_passent(le_socle, le_poteau):
    p = PARAMS
    for x, y in p.pied_vis:
        corps = cylindre(x, y, -p.socle_epaisseur - 1, 2.25, p.z_tete_vis_pied + p.vis_pied_longueur + p.socle_epaisseur + 1)
        assert ((le_socle + le_poteau) & corps).volume < VIDE


def test_tetes_de_vis_sous_le_socle(le_socle):
    # têtes Ø 9 (ISO 4762, 5 mm) + 0,5 mm d'affaissement du plafond imprimé en pont
    p = PARAMS
    for x, y in p.pied_vis:
        assert (le_socle & cylindre(x, y, -p.socle_epaisseur - 1, 4.5, 1 + 5 + 0.5)).volume < VIDE


def test_semelle_chanfreinee(le_poteau):
    # bande de 0,2 mm au bord du dessous de la semelle, sur 0,25 mm : vide (pied d'éléphant)
    p = PARAMS
    bande = poteau.semelle_bande(p, 1, 0.2, p.z_semelle - 1, 1.25)
    assert (le_poteau & bande).volume < VIDE


def test_vis_de_patte_ne_bute_pas_sur_le_montant(le_poteau):
    p = PARAMS
    z = p.z_appui_tete - p.plateau_epaisseur - 12
    corps = Pos(p.x_trou, p.patte_decalage, z) * oblong(2 * p.reglage_patte, 4.5, 13)
    assert (le_poteau & corps).volume < VIDE


def test_poteau_inchange():
    # le poteau ne dépend pas de l'épaisseur du socle
    assert poteau.poteau(replace(PARAMS, socle_epaisseur=20)).volume == pytest.approx(
        poteau.poteau(PARAMS).volume, rel=1e-9
    )


# --- Assertions ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    ("variante", "message"),
    [
        ({"vis_pied_longueur": 10}, "vis du pied trop courte"),
        ({"vis_pied_longueur": 30}, "trou du pied trop court"),
        ({"pied_vis_recul": (-40, 6.5)}, "vis trop près du magnétomètre"),
        ({"batterie_position": (58, 30)}, "fil de batterie"),
        ({"support_epaisseur": 14}, "support trop épais pour le socle"),
        ({"socle_min": (140, 100)}, "le socle ne couvre pas le champ"),
        ({"vis_longueur": 12}, "vis de jonction trop courte"),  # 12 : assez pour la patte (10,98), pas pour la jonction (13,6)
        ({"nervure": (40, 40, 5)}, "semelle du poteau dans le champ"),
        ({"empreinte_profondeur": 8}, "empreinte de la semelle trop profonde"),
        ({"batterie_position": (58, -20)}, "empreinte de la semelle sur la poche de batterie"),
        ({"pied_trou_profondeur": 200, "vis_pied_longueur": 120}, "vis du pied trop longue"),
        ({"capteur_rotation": 0}, "montant ou renforts dans le champ"),
        ({"vis_longueur": 10}, "vis trop courte : elle doit dépasser"),
        ({"bord_hauteur": 6, "cale_epaisseur": 5}, "bord trop bas"),
    ],
)
@pytest.mark.parametrize("piece", ["socle", "poteau", "support", "bras", "cale"])
def test_assertions(variante, message, piece):
    # comme en OpenSCAD, toutes les assertions de la potence s'appliquent à chaque pièce, dans le même ordre
    from cad import cale, tete

    fabriquer = {"socle": socle.socle, "poteau": poteau.poteau, "support": support.support_v1c, "bras": tete.bras,
                 "cale": lambda q: cale.cale(replace(q, cale_epaisseur=q.cale_epaisseur or 1))}[piece]
    with pytest.raises(ValueError, match=message):
        fabriquer(replace(PARAMS, **variante))


def test_boite_formes():
    # la boîte de base garde la convention d'OpenSCAD : coin d'origine
    b = boite(1, 2, 3, 4, 5, 6).bounding_box()
    assert (b.min.X, b.min.Y, b.min.Z, b.max.X, b.max.Y, b.max.Z) == pytest.approx((1, 2, 3, 5, 7, 9))
