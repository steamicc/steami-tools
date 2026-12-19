"""Plateau de rangement d'une carte V1c : se pose sur le socle du banc et s'empile au pas de son épaisseur."""

import math
from dataclasses import replace

from build123d import Kind, Polygon, Pos, Rot, offset

from cad.carte import carte_face, cuvette, repere_carte, repere_jacdac
from cad.formes import boite, cylindre, plaque
from cad.support import batterie_tunnel, trous_des_pions
from cad.verifications import verifier_potence

RECUL_JACDAC = 9  # la cuvette entaille le rebord sur 6 mm, il en fait 2,5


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
        haut = -p.pcb_epaisseur - p.plateau_rebord_epaisseur - k * pas
        volume += plaque(palier, -e - 1, haut + e + 1)
    return repere_carte(p, volume)


def bossage_pion_1(p):
    """Matière autour du trou du pion 1, qui tombe sous le bord de la carte (sans le trou)."""
    x, y = p.pions[0]
    bas = -p.support_epaisseur + p.bossage_retrait
    haut = -p.pcb_epaisseur - p.plateau_rebord_epaisseur
    return cylindre(x, y, bas, p.bossage_rayon, haut - bas) & bloc(p)


def logement_jacdac(p, i):
    """Logement du connecteur de l'ergot i (0 : J6, 1 : J5) : longueur au-delà de la carte, largeur."""
    longueur = p.jacdac[0] - p.jacdac_recouvrement + p.jeu_traverse[1 - i]
    return longueur, p.jacdac[1] + 2 * p.jeu_jacdac


def passages_jacdac(p):
    """Passages des câbles Jacdac : (matière des traverses à ajouter, volume à retirer)."""
    e = p.support_epaisseur
    dessus, dessous = p.encoche_cable
    traverses = retraits = None
    for i, ergot in enumerate(p.jacdac_gerber):
        longueur, largeur = logement_jacdac(p, i)
        traverse = boite(longueur, -largeur / 2 - 1, -e, 100, largeur + 2, e - dessus)
        # connecteur : de part en part, depuis l'intérieur du rebord (sinon il en reste des éclats détachés)
        retrait = boite(-RECUL_JACDAC, -largeur / 2, -e - 1, longueur + RECUL_JACDAC, largeur, e + 2)
        retrait += boite(longueur - 1, -largeur / 2, -dessus, 101, largeur, dessus + 1)  # câble de cette carte
        retrait += boite(longueur - 1, -largeur / 2, -e - 1, 101, largeur, dessous + 1)  # câble de celle du dessous
        traverse, retrait = (repere_carte(p, repere_jacdac(p, ergot, v)) for v in (traverse, retrait))
        traverses = traverse if traverses is None else traverses + traverse
        retraits = retrait if retraits is None else retraits + retrait
    return traverses & bloc(p), retraits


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


def plateau_carte(p):
    """Plateau d'une carte V1c, en place dans le logement du socle (dessus à z = 0)."""
    verifier_potence(p)
    traverses, passages = passages_jacdac(p)
    piece = bloc(p) - cuvette(replace(p, usb_profondeur=p.plateau_usb_profondeur)) - ouverture(p) - batterie_tunnel(p)
    piece = piece + bossage_pion_1(p) + traverses
    return piece - passages - trous_des_pions(p) - degagement_usb(p) - prises(p) - creux_etiquette(p)


def plateau_carte_a_plat(p):
    """Plateau pour l'impression, dessous à z = 0."""
    return Pos(0, 0, p.support_epaisseur) * plateau_carte(p)
