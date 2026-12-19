"""Placement de la carte et cuvette, et volumes de contrôle de la carte.

Les formes sont décrites dans le repère du Gerber, puis placées dans le repère de la potence
par `repere_carte()`.
"""

from build123d import Kind, Polygon, Pos, Rot, offset

from cad.formes import boite, cylindre, plaque


def repere_carte(p, objet):
    """Place un objet exprimé dans le repère du Gerber dans le repère de la potence."""
    cx, cy = p.carte_centre
    dx, dy = p.decalage_carte
    return Pos(dx, dy, 0) * Rot(0, 0, p.carte_rotation) * Pos(-cx, -cy, 0) * objet


def repere_j8(p, objet):
    """Repère de J8 (Gerber) : +X vers l'extérieur de la carte, perpendiculaire aux pastilles."""
    return Pos(*p.j8_gerber, 0) * Rot(0, 0, p.j8_angle + 90) * objet


def repere_jacdac(p, ergot, objet):
    """Repère d'un ergot Jacdac (Gerber) : origine sur le bord de la carte, +X vers l'extérieur."""
    s = 1 if ergot[0] > 0 else -1
    (bx0, _), (bx1, _) = p.carte_bbox
    bord = bx1 if s > 0 else -bx0
    return Pos(s * bord, ergot[1], 0) * Rot(0, 0, 0 if s > 0 else 180) * objet


def carte_face(p):
    """Contour de la carte, face du plan XY, repère du Gerber."""
    return Polygon(*p.carte_contour, align=None)


def cuvette(p, pince=True, grove_deborde=True):
    """Volume retiré du support (dessus du support à z = 0), avec ou sans la rainure de la pince SWD.

    grove_deborde=False arrête les poches Grove au bord de la carte : au-delà, leur plafond s'imprime dans le vide.
    """
    pcb, zc = p.pcb_epaisseur, p.z_creux
    face = carte_face(p)
    # logement du circuit : il repose sur le rebord à z = -pcb_epaisseur
    volume = plaque(offset(face, p.jeu_carte, kind=Kind.ARC), -pcb, pcb + 1)
    # creux sous la carte, pour les composants du dessous
    volume += plaque(offset(face, -p.rebord, kind=Kind.ARC), -zc, zc + 1)
    # encoches pour les doigts
    for sx in (-1, 1):
        volume += cylindre(sx * p.doigt_gerber[0], p.doigt_gerber[1], -zc, p.doigt_rayon, zc + 1)
    # place des connecteurs Grove (V1b) : rebord ouvert, sous le circuit seulement
    (gx0, gy0), (gx1, gy1) = p.grove_gerber
    for sx in (-1, 1):
        poche = boite(gx0 if sx > 0 else -gx1, gy0, -zc, gx1 - gx0, gy1 - gy0, zc - pcb)
        if not grove_deborde:
            poche &= plaque(offset(face, p.jeu_carte, kind=Kind.ARC), -zc, zc)
        volume += poche
    # passage de la fiche USB-C, jusqu'au bord du socle
    volume += Rot(0, 0, p.usb_angle) * boite(
        -p.usb_largeur / 2, p.usb_rayon_depart, -p.usb_profondeur, p.usb_largeur, 200, p.usb_profondeur + 1
    )
    # rainure de la pince SWD sur J8 : de sous le bord de la carte jusqu'hors du socle
    if pince:
        w = p.pince[1] + 2 * p.jeu_pince
        volume += repere_j8(p, boite(-p.pince_bout - 3, -w / 2, -zc, 200, w, zc + 1))
    # rainures des connecteurs Jacdac, ouvertes vers le haut : le câble se relève au-delà
    largeur = p.jacdac[1] + 2 * p.jeu_jacdac
    profondeur = p.pcb_epaisseur + p.jacdac[2] + 1
    for ergot in p.jacdac_gerber:
        volume += repere_jacdac(p, ergot, boite(-6, -largeur / 2, -profondeur, 6 + 20, largeur, profondeur + 1))
    return repere_carte(p, volume)


def carte_enveloppe(p):
    """Carte V1c et ses composants (contrôle) : le circuit seul au bout micro:bit, sans composant."""
    face = carte_face(p)
    bas, haut = -p.pcb_epaisseur - p.carte_sous, p.carte_dessus
    composants = plaque(face, 0, haut) + plaque(offset(face, -p.rebord, kind=Kind.ARC), bas, -bas)
    composants &= boite(-100, p.carte_bord_nu, bas - 1, 200, 200, haut - bas + 2)
    return repere_carte(p, plaque(face, -p.pcb_epaisseur, p.pcb_epaisseur) + composants)


def connecteurs_j3_j4(p):
    """Connecteurs J3 et J4 de la V1c, sous la carte et près du bord (contrôle), dans le repère de la potence."""
    (x, y), (largeur, profondeur), h, angle = p.j3_j4
    corps = boite(-largeur / 2, -profondeur / 2, -p.pcb_epaisseur - h, largeur, profondeur, h)
    return repere_carte(p, Pos(x, y, 0) * Rot(0, 0, angle) * corps + Pos(-x, y, 0) * Rot(0, 0, -angle) * corps)


def pince_j8(p):
    """Pince pogo fermée sur J8 (contrôle), dans le repère de la potence."""
    longueur, largeur, epaisseur = p.pince
    pince = boite(-p.pince_bout, -largeur / 2, -p.pcb_epaisseur - p.pince_machoire, longueur, largeur, epaisseur)
    return repere_carte(p, repere_j8(p, pince))


def jacdac_connecteurs(p):
    """Connecteurs Jacdac branchés sur J5 et J6 (contrôle), dans le repère de la potence."""
    longueur, largeur, epaisseur = p.jacdac
    connecteur = boite(-p.jacdac_recouvrement, -largeur / 2, -p.pcb_epaisseur - epaisseur, longueur, largeur,
                       p.pcb_epaisseur + 2 * epaisseur)
    volume = None
    for ergot in p.jacdac_gerber:
        place = repere_jacdac(p, ergot, connecteur)
        volume = place if volume is None else volume + place
    return repere_carte(p, volume)


def fiche_usb(p):
    """Fiche USB-C branchée sous le circuit (contrôle), dans le repère de la potence."""
    return repere_carte(p, Rot(0, 0, p.usb_angle) * boite(-5, p.usb_rayon_depart + 1, -6.5, 10, 20, 6.5))


def connecteurs_grove(p):
    """Connecteurs Grove de la V1b, sous la carte (contrôle), dans le repère de la potence."""
    (gx0, gy0), (gx1, gy1) = p.grove_gerber
    volume = None
    for sx in (-1, 1):
        place = boite(gx0 if sx > 0 else -gx1, gy0, -(p.pcb_epaisseur + 7), gx1 - gx0, gy1 - gy0, 7 - 0.01)
        volume = place if volume is None else volume + place
    return repere_carte(p, volume)
