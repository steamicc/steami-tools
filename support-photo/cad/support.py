"""Support V1c « banc » (scad/potence_corps.scad) et gabarit d'essai de la cuvette (potence.scad)."""

from build123d import Kind, Pos, SlotCenterToCenter, extrude, offset

from cad.carte import carte_face, cuvette, repere_carte
from cad.formes import boite, cylindre, plaque


def batterie_tunnel(p):
    """Tunnel du fil, depuis le creux sous la carte (support) jusqu'à la poche (socle)."""
    bp, b, t = p.batterie_position, p.batterie, p.tunnel
    return boite(10, bp[1] + b[1] / 2 + 1 - t[0] / 2, -p.z_creux, bp[0] - 10 + 1, t[0], t[1])


def trous_des_pions(p):
    """Pion 1 : trou rond ; pion 2 : boutonnière selon X ; borgnes par le dessous."""
    d, h = p.pion
    dt = d + 2 * p.jeu_pion
    (x1, y1), (x2, y2) = p.pions
    z = -p.support_epaisseur - 1
    rond = cylindre(x1, y1, z, dt / 2, h + 1.2)
    boutonniere = Pos(x2, y2, z) * extrude(SlotCenterToCenter(2 * p.boutonniere, dt), amount=h + 1.2)
    return rond + boutonniere


def verifier_support(p):
    """Assertions de scad/potence_corps.scad pour le support : lève ValueError avec le même message."""
    if p.support_epaisseur < p.z_creux + 2:
        raise ValueError("creux sous la carte trop profond pour le support")
    if max(c[0] for c in p.cuvette_coins) + p.jeu_carte + 2 > p.logement_x_max - p.jeu_support:
        raise ValueError("logement trop étroit pour la cuvette de la V1c")


def support_v1c(p):
    """Plaque du logement portant la cuvette de la carte, posée sur les pions (dessus à z = 0)."""
    verifier_support(p)
    x0 = -p.socle_xy[0] / 2
    y0 = p.logement[0][1] + p.jeu_support
    e = p.support_epaisseur
    plaque_logement = boite(x0, y0, -e, p.logement_x_max - p.jeu_support - x0, p.socle_xy[1] / 2 - y0, e)
    return plaque_logement - cuvette(p) - batterie_tunnel(p) - trous_des_pions(p)


def support_v1c_a_plat(p):
    """Support de la V1c pour l'impression, dessous à z = 0."""
    return Pos(0, 0, p.support_epaisseur) * support_v1c(p)


def gabarit_carte_a_plat(p):
    """Essai rapide de la cuvette : le support réduit à 6 mm autour de la carte, dessous à z = 0."""
    e = p.support_epaisseur
    contour = repere_carte(p, offset(carte_face(p), 6, kind=Kind.ARC))
    return Pos(0, 0, e) * (plaque(contour, -e, e) - cuvette(p))
