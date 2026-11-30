"""Support V1c en build123d : équivalent au STL OpenSCAD, et libre pour la pince, Jacdac, l'USB-C et les Grove."""

from pathlib import Path

import pytest

pytest.importorskip("build123d")

import numpy as np  # noqa: E402

from cad import carte, support  # noqa: E402
from cad.parametres import PARAMS  # noqa: E402

STL = Path(__file__).resolve().parents[2] / "stl"
VIDE = 1e-3  # mm³ : en dessous, une intersection est considérée comme vide


def stl_boite_volume(chemin):
    """Boîte englobante (min, max) et volume d'un STL ASCII ou binaire."""
    donnees = Path(chemin).read_bytes()
    if donnees[:5] == b"solid" and b"facet" in donnees[:400]:
        sommets = [
            [float(v) for v in ligne.split()[1:4]]
            for ligne in donnees.decode().splitlines()
            if ligne.strip().startswith("vertex")
        ]
        triangles = np.array(sommets).reshape(-1, 3, 3)
    else:
        n = int(np.frombuffer(donnees[80:84], "<u4")[0])
        type_facette = np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
        triangles = np.frombuffer(donnees[84 : 84 + 50 * n], dtype=type_facette)["v"].astype(float)
    volumes = np.einsum("ij,ij->i", triangles[:, 0], np.cross(triangles[:, 1], triangles[:, 2])) / 6
    centres = triangles.sum(axis=1) / 4  # tétraèdres (origine, v0, v1, v2)
    points = triangles.reshape(-1, 3)
    return points.min(0), points.max(0), volumes.sum(), (volumes[:, None] * centres).sum(0) / volumes.sum()


def verifier_equivalence(piece, stl, centre_tolerance=1e-3, boite_tolerance=0.01, volume_tolerance=2e-4):
    from build123d import CenterOf

    mini, maxi, volume, centre = stl_boite_volume(STL / stl)
    boite = piece.bounding_box()
    assert (boite.min.X, boite.min.Y, boite.min.Z) == pytest.approx(tuple(mini), abs=boite_tolerance)
    assert (boite.max.X, boite.max.Y, boite.max.Z) == pytest.approx(tuple(maxi), abs=boite_tolerance)
    # tolérance : les cercles d'OpenSCAD sont des polygones à 96 côtés ($fn), ceux de build123d de vrais arcs
    assert piece.volume == pytest.approx(volume, rel=volume_tolerance)
    # le centre de masse voit un détail déplacé sans changement de volume (poche, écrou, nervure)
    c = piece.center(CenterOf.MASS)
    assert (c.X, c.Y, c.Z) == pytest.approx(tuple(centre), abs=centre_tolerance)


@pytest.fixture(scope="module")
def support_v1c():
    return support.support_v1c(PARAMS)


def test_support_equivalent():
    verifier_equivalence(support.support_v1c_a_plat(PARAMS), "support-v1c.stl")


def test_gabarit_carte_equivalent():
    # presque tout en bords courbes : la facettisation d'OpenSCAD ($fn = 96) déplace le centre de masse de ~2 µm
    verifier_equivalence(support.gabarit_carte_a_plat(PARAMS), "gabarit-carte.stl", centre_tolerance=3e-3)


def test_pince_ne_touche_pas_le_support(support_v1c):
    assert (support_v1c & carte.pince_j8(PARAMS)).volume < VIDE


def test_jacdac_ne_touche_pas_le_support(support_v1c):
    assert (support_v1c & carte.jacdac_connecteurs(PARAMS)).volume < VIDE


def test_place_usb(support_v1c):
    # la fiche USB-C est branchée sous le circuit : le passage descend jusqu'à 6,5 mm sous le dessus
    assert (support_v1c & carte.fiche_usb(PARAMS)).volume < VIDE


def test_place_grove(support_v1c):
    # V1b : les deux connecteurs Grove, sous la carte et au bord, ne reposent pas sur le rebord
    assert (support_v1c & carte.connecteurs_grove(PARAMS)).volume < VIDE


def test_pince_detectee_si_rainure_trop_etroite():
    # le contrôle de la pince n'est pas vide quand la rainure est plus étroite que la pince
    from dataclasses import replace

    etroit = replace(PARAMS, jeu_pince=-1)
    assert (support.support_v1c(etroit) & carte.pince_j8(etroit)).volume > 1


def _pion(p, x, y):
    from cad.formes import cylindre

    return cylindre(x, y, -p.support_epaisseur, p.pion[0] / 2, p.pion[1])


def test_pions_entrent_dans_leurs_trous(support_v1c):
    # les pions Ø 4 (pion 1 : trou rond ; pion 2 : boutonnière) ne touchent pas le support
    for x, y in PARAMS.pions:
        assert (support_v1c & _pion(PARAMS, x, y)).volume < VIDE


@pytest.mark.parametrize("dx, dy", [(0.15, 0), (-0.15, 0), (0, 0.15), (0, -0.15)])
def test_trou_rond_cale_le_pion_1(support_v1c, dx, dy):
    # jeu de 0,1 mm : décalé de 0,15 mm, le pion 1 touche son trou rond
    x, y = PARAMS.pions[0]
    assert (support_v1c & _pion(PARAMS, x + dx, y + dy)).volume > VIDE


def test_boutonniere_libre_selon_x(support_v1c):
    # le pion 2 glisse de ±2 mm selon X dans sa boutonnière, mais pas selon Y
    x, y = PARAMS.pions[1]
    for dx in (-1.9, 1.9):
        assert (support_v1c & _pion(PARAMS, x + dx, y)).volume < VIDE
    assert (support_v1c & _pion(PARAMS, x, y + 0.15)).volume > VIDE


def test_creux_trop_profond_pour_le_support():
    from dataclasses import replace

    with pytest.raises(ValueError, match="creux sous la carte trop profond pour le support"):
        support.support_v1c(replace(PARAMS, carte_dessous=12))


def test_logement_trop_etroit():
    from dataclasses import replace

    with pytest.raises(ValueError, match="logement trop étroit pour la cuvette de la V1c"):
        support.support_v1c(replace(PARAMS, logement_x_max=30))
