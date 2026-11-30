"""Support V1c en build123d : équivalent au STL OpenSCAD, et libre pour la pince, Jacdac, l'USB-C et les Grove."""

from pathlib import Path

import numpy as np
import pytest

pytest.importorskip("build123d")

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
    volume = np.einsum("ij,ij->i", triangles[:, 0], np.cross(triangles[:, 1], triangles[:, 2])).sum() / 6
    points = triangles.reshape(-1, 3)
    return points.min(0), points.max(0), volume


def verifier_equivalence(piece, stl):
    mini, maxi, volume = stl_boite_volume(STL / stl)
    boite = piece.bounding_box()
    assert (boite.min.X, boite.min.Y, boite.min.Z) == pytest.approx(tuple(mini), abs=0.01)
    assert (boite.max.X, boite.max.Y, boite.max.Z) == pytest.approx(tuple(maxi), abs=0.01)
    assert piece.volume == pytest.approx(volume, rel=1e-4)


@pytest.fixture(scope="module")
def support_v1c():
    return support.support_v1c(PARAMS)


def test_support_equivalent():
    verifier_equivalence(support.support_v1c_a_plat(PARAMS), "support-v1c.stl")


def test_gabarit_carte_equivalent():
    verifier_equivalence(support.gabarit_carte_a_plat(PARAMS), "gabarit-carte.stl")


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
