"""Plateau de rangement d'une carte V1c : se pose sur le socle du banc et s'empile au pas de son épaisseur."""

import math
from dataclasses import replace
from functools import lru_cache

from build123d import Kind, Polygon, Pos, Rot, offset

from cad.carte import carte_face, cuvette, repere_carte, repere_jacdac
from cad.formes import boite, cylindre, oblong, plaque
from cad.support import batterie_tunnel, trous_des_pions
from cad.verifications import verifier_potence

RECUL_JACDAC = 9  # la cuvette entaille le rebord sur 6 mm, il en fait 2,5


def params_plateau(p):
    """Variante pour les plateaux : J6 seul, près du bord (J5 et la pince SWD restent au support du banc)."""
    return replace(p, usb_profondeur=p.plateau_usb_profondeur, jacdac_gerber=p.jacdac_gerber[:1])


def gabarit(p):
    """Encombrement d'un plateau dans le logement du socle : (x0, y0), (x1, y1)."""
    return ((-p.socle_xy[0] / 2, p.logement[0][1] + p.jeu_support),
            (p.logement_x_max - p.jeu_support, p.socle_xy[1] / 2))


def bloc(p):
    """Plaque pleine au gabarit, de l'épaisseur d'un plateau, dessus à z = 0."""
    (x0, y0), (x1, y1) = gabarit(p)
    e = p.support_epaisseur
    return boite(x0, y0, -e, x1 - x0, y1 - y0, e)


def simplifier(points, tolerance=0.05):
    """Contour allégé (Douglas-Peucker) : les paliers n'ont pas besoin des 431 points du Gerber."""
    def reduire(q):
        (ax, ay), (bx, by) = q[0], q[-1]
        d = math.dist(q[0], q[-1]) or 1
        ecarts = [abs((bx - ax) * (ay - y) - (ax - x) * (by - ay)) / d for x, y in q[1:-1]]
        if not ecarts or max(ecarts) <= tolerance:
            return [q[0], q[-1]]
        i = ecarts.index(max(ecarts)) + 1
        return reduire(q[:i + 1])[:-1] + reduire(q[i:])

    points = [tuple(q) for q in points]
    loin = max(range(len(points)), key=lambda i: math.dist(points[0], points[i]))
    return reduire(points[:loin + 1])[:-1] + reduire(points[loin:] + points[:1])[:-1]


def ouverture(p):
    """Ouverture sous la carte. Sous le rebord d'appui, elle s'élargit par paliers à 45° jusqu'au contour de la carte."""
    face, e, pas = carte_face(p), p.support_epaisseur, 0.5
    volume = plaque(offset(face, -p.rebord, kind=Kind.ARC), -e - 1, e + 1 - p.pcb_epaisseur)
    simple = Polygon(*simplifier(p.carte_contour), align=None)
    largeur = p.rebord + p.jeu_carte
    for k in range(1, math.ceil(largeur / pas) + 1):
        palier = offset(simple, min(k * pas, largeur) - p.rebord, kind=Kind.ARC)
        # au plus `rebord` : au droit du bord de la carte du dessous, il reste de la place pour ses composants
        haut = -p.pcb_epaisseur - p.plateau_rebord_epaisseur - min(k * pas, p.rebord)
        volume += plaque(palier, -e - 1, haut + e + 1)
    return repere_carte(p, volume)


def pions_de_pile(p):
    """Deux pions sur le dessus, hors de la carte : ils placent le plateau du dessus et interdisent le demi-tour."""
    d, h = p.pion
    (x1, y1), (x2, y2) = p.pions_pile
    return cylindre(x1, y1, 0, d / 2, h) + cylindre(x2, y2, 0, d / 2, h)


def trous_de_pile(p):
    """Trous des pions de pile, borgnes par le dessous : rond, puis boutonnière selon X."""
    d = p.pion[0] + 2 * p.jeu_pion
    h = p.pion[1] + 1.2
    (x1, y1), (x2, y2) = p.pions_pile
    z = -p.support_epaisseur - 1
    return cylindre(x1, y1, z, d / 2, h) + Pos(x2, y2, z) * oblong(2 * p.boutonniere_pile, d, h)


def passage_jacdac(p):
    """Passage du câble de J6, p venant de params_plateau : (matière de la traverse à ajouter, volume à retirer)."""
    e = p.support_epaisseur
    dessus, dessous = p.encoche_cable
    ergot, = p.jacdac_gerber
    longueur = p.jacdac[0] - p.jacdac_recouvrement + p.jeu_traverse  # au-delà du bord de la carte
    largeur = p.jacdac[1] + 2 * p.jeu_jacdac
    traverse = boite(longueur, -largeur / 2 - 1, -e, 100, largeur + 2, e - dessus)
    # connecteur : de part en part, depuis l'intérieur du rebord (sinon il en reste des éclats détachés)
    retrait = boite(-RECUL_JACDAC, -largeur / 2, -e - 1, longueur + RECUL_JACDAC, largeur, e + 2)
    retrait += boite(longueur - 1, -largeur / 2, -dessus, 101, largeur, dessus + 1)  # câble de cette carte
    retrait += boite(longueur - 1, -largeur / 2, -e - 1, 101, largeur, dessous + 1)  # câble de celle du dessous
    traverse, retrait = (repere_carte(p, repere_jacdac(p, ergot, v)) for v in (traverse, retrait))
    return traverse & bloc(p), retrait


def degagement_j5(p):
    """Dégagement de l'ergot J5, jusqu'au bord de la carte : sans lui, des languettes entreraient dans ses fentes."""
    largeur = p.jacdac[1] + 2 * p.jeu_jacdac
    e = p.support_epaisseur
    return repere_carte(p, repere_jacdac(p, p.jacdac_gerber[1], boite(
        -RECUL_JACDAC, -largeur / 2, -e - 1, RECUL_JACDAC + p.jeu_carte, largeur, e + 2)))


def degagement_usb(p):
    """Creux sous le plateau, au-dessus de la fiche USB-C de la carte du dessous."""
    h = p.plateau_usb_degagement
    return repere_carte(p, Rot(0, 0, p.usb_angle) * boite(
        -p.usb_largeur / 2, p.usb_rayon_depart, -p.support_epaisseur - 1, p.usb_largeur, 200, h + 1))


def prises(p):
    """Encoches pour les doigts sur les côtés ±X, sur toute la hauteur : la paroi du socle est à 0,2 mm côté +X."""
    (x0, _), (x1, _) = gabarit(p)
    longueur, profondeur = p.prise
    e = p.support_epaisseur
    return (boite(x0 - 1, p.prise_y[0] - longueur / 2, -e - 1, profondeur + 1, longueur, e + 2)
            + boite(x1 - profondeur, p.prise_y[1] - longueur / 2, -e - 1, profondeur + 1, longueur, e + 2))


def creux_etiquette(p):
    largeur, hauteur, profondeur = p.etiquette
    y1 = gabarit(p)[1][1]
    return boite(p.etiquette_x - largeur / 2, y1 - profondeur, -(p.support_epaisseur + hauteur) / 2,
                 largeur, profondeur + 1, hauteur)


@lru_cache(maxsize=4)  # environ 30 s de calcul
def plateau_carte(p):
    """Plateau d'une carte V1c, en place dans le logement du socle (dessus à z = 0)."""
    verifier_potence(p)
    j5 = degagement_j5(p)
    p = params_plateau(p)
    traverse, passage = passage_jacdac(p)
    piece = bloc(p) - cuvette(p, pince=False) - ouverture(p) - batterie_tunnel(p)
    piece = piece + traverse - passage - j5 - degagement_usb(p) - prises(p) - creux_etiquette(p)
    return piece - trous_des_pions(p) - trous_de_pile(p) + pions_de_pile(p)


def plateau_carte_a_plat(p):
    """Plateau pour l'impression, dessous à z = 0."""
    return Pos(0, 0, p.support_epaisseur) * plateau_carte(p)


def eprouvette_jacdac_a_plat(p):
    """Essai rapide du côté J6, le plus serré : logement du connecteur, traverse et bord de la carte."""
    e = p.support_epaisseur
    return Pos(0, 0, e) * (plateau_carte(p) & boite(15, 0, -e - 1, 100, 30, e + 2))
