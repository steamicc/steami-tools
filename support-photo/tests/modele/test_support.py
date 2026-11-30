"""Support V1c : libre pour la pince, Jacdac, l'USB-C et les Grove ; pions et assertions."""

import pytest

pytest.importorskip("build123d")

from cad import carte, support  # noqa: E402
from cad.parametres import PARAMS  # noqa: E402

from outils_stl import VIDE  # noqa: E402


@pytest.fixture(scope="module")
def support_v1c():
    return support.support_v1c(PARAMS)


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
