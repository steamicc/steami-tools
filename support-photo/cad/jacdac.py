"""Plateau Jacdac : table percée au pas EC30, picots et potelets amovibles.

Les trous de fixation des modules portent les signaux et l'alimentation du bus : tout y est en plastique.
"""

from build123d import Align, Cone, Location, Pos, Rot
from OCP.gp import gp_Trsf

from cad.carte import repere_carte, repere_jacdac
from cad.formes import boite, cylindre, oblong
from cad.plateau import bloc, gabarit, params_plateau, trous_de_pile
from cad.support import trous_des_pions
from cad.verifications import verifier_potence

# Entraxe des trous en pas de grille (largeur, hauteur) : catalogue github.com/jacdac/jacdac, devices/kittenbot
MODULES = {
    "curseur": (5, 2),
    "bouton rotatif": (3, 2),
    "bouton carré": (3, 2),
    "lumière": (2, 2),
    "aimant": (2, 2),
    "anneau": (3, 3),
}
# (module, colonne, rangée) du premier trou ; les deux dernières rangées restent aux câbles et au concentrateur
RANGEMENT_KIT_A = [
    ("curseur", 0, 0), ("bouton rotatif", 6, 0),
    ("bouton carré", 0, 3), ("lumière", 4, 3), ("aimant", 7, 3),
    ("anneau", 0, 6), ("bouton carré", 4, 6),
]


def trou(p, colonne, rangee):
    """Centre (x, y) d'un trou de la grille, depuis le coin (-X, -Y)."""
    return (p.grille_origine[0] + colonne * p.grille_pas, p.grille_origine[1] + rangee * p.grille_pas)


def tronc(z, r0, r1, h):
    return Pos(0, 0, z) * Cone(r0, r1, h, align=(Align.CENTER, Align.CENTER, Align.MIN))


def bossages(p):
    """Matière sous la table, autour des trous des pions du banc et de la pile (sans les trous)."""
    d, e, t = 2 * p.bossage_rayon, p.support_epaisseur, p.table_epaisseur
    (x1, y1), (x2, y2) = p.pions
    (x3, y3), (x4, y4) = p.pions_pile
    bas = -e + p.bossage_retrait  # le pion 1 tombe au-dessus du bord de la carte du dessous
    volume = cylindre(x1, y1, bas, p.bossage_rayon, -t - bas)
    volume += Pos(x2, y2, -e) * oblong(2 * p.boutonniere, d, e - t)
    volume += cylindre(x3, y3, -e, p.bossage_rayon, e - t)
    volume += Pos(x4, y4, -e) * oblong(2 * p.boutonniere_pile, d, e - t)
    return volume & bloc(p)


def passages(p):
    """Ouvertures de la jupe : câble Jacdac de la carte du dessous, et prises pour les doigts sous la table."""
    e = p.support_epaisseur
    largeur = p.jacdac[1] + 2 * p.jeu_jacdac
    ergot, = params_plateau(p).jacdac_gerber
    volume = repere_carte(p, repere_jacdac(p, ergot, boite(0, -largeur / 2, -e - 1, 100, largeur, p.jupe_passage + 1)))
    (x0, _), (x1, _) = gabarit(p)
    longueur = p.jupe_prise
    for x, y in ((x0 - 1, p.jupe_prise_y[0]), (x1 - p.jupe - 1, p.jupe_prise_y[1])):
        volume += boite(x, y - longueur / 2, -e - 1, p.jupe + 2, longueur, e - p.table_epaisseur + 1)
    return volume


def plateau_jacdac(p):
    """Table percée sur une jupe, en place dans le logement du socle (dessus à z = 0)."""
    verifier_potence(p)
    e, t, j = p.support_epaisseur, p.table_epaisseur, p.jupe
    (x0, y0), (x1, y1) = gabarit(p)
    piece = bloc(p) - boite(x0 + j, y0 + p.jupe_moins_y, -e - 1, x1 - x0 - 2 * j, y1 - y0 - j - p.jupe_moins_y, e - t + 1)
    piece = piece - passages(p) + bossages(p) - trous_des_pions(p) - trous_de_pile(p)
    r = p.picot_tige[0] / 2 + p.jeu_tige
    trous = [trou(p, c, g) for c in range(p.grille[0]) for g in range(p.grille[1])]
    k = p.chanfrein_tige
    return piece - [cylindre(x, y, -t, r, t + 1) for x, y in trous] - [Pos(x, y, 0) * tronc(-k, r, r + k, k) for x, y in trous]


def plateau_jacdac_a_plat(p):
    """Plateau pour l'impression : retourné, la table sur le plateau d'impression."""
    return Rot(180, 0, 0) * plateau_jacdac(p)


def tige(p):
    """Tige d'un picot ou d'un potelet, bout chanfreiné en z = 0 : au repos, plus grosse que le trou de la table."""
    r = p.picot_tige[0] / 2 + p.jeu_tige + p.serrage_tige
    h, k = p.picot_tige[1], p.chanfrein_tige
    return tronc(0, r - k, r, k) + cylindre(0, 0, k, r, h - k)


def fendre(p, piece):
    """Fente dans le plan XZ, de la tige jusqu'au-dessus : les deux moitiés se resserrent à l'enfoncement."""
    largeur, entame = p.picot_fente
    return piece - boite(-10, -largeur / 2, -1, 20, largeur, p.picot_tige[1] + entame + 1)


def coucher(p, debout):
    """Pièce debout couchée sur un méplat côté -X, axe selon +X, pour l'imprimer sans support."""
    m = p.picot_meplat
    quart = gp_Trsf()  # (x, y, z) -> (-z, y, x + m) : matrice exacte, sans cosinus à 1e-16 qui varient d'une machine à l'autre
    quart.SetValues(0, 0, -1, 0, 0, 1, 0, 0, 1, 0, 0, m)
    return Location(quart) * (debout - boite(-20, -20, -1, 20 - m, 40, 100))


def picot_debout(p):
    """Picot tige en bas : tige fendue, collerette qui porte le module, téton chanfreiné."""
    (_, ht), (dc, hc), (dn, hn) = p.picot_tige, p.picot_collerette, p.picot_teton
    pointe = 0.5
    return fendre(p, tige(p) + cylindre(0, 0, ht, dc / 2, hc)
                  + cylindre(0, 0, ht + hc, dn / 2, hn - pointe) + tronc(ht + hc + hn - pointe, dn / 2, dn / 2 - pointe, pointe))


def picot_a_plat(p):
    return coucher(p, picot_debout(p))


def picot(p, colonne, rangee):
    """Picot enfoncé dans un trou de la grille (tige au repos, non refermée)."""
    return Pos(*trou(p, colonne, rangee), -p.picot_tige[1]) * picot_debout(p)


def potelet_debout(p):
    """Potelet tige en bas : on y enroule les câbles, que la tête retient."""
    (_, ht), (dc, _), (d, h, tete) = p.picot_tige, p.picot_collerette, p.potelet
    evase = (tete - d) / 2
    return fendre(p, tige(p) + tronc(ht, dc / 2, d / 2, (d - dc) / 2)
                  + cylindre(0, 0, ht + (d - dc) / 2, d / 2, h - (d - dc) / 2 - evase - 1)
                  + tronc(ht + h - evase - 1, d / 2, tete / 2, evase) + cylindre(0, 0, ht + h - 1, tete / 2, 1))


def potelet_a_plat(p):
    return coucher(p, potelet_debout(p))


def module(p, entraxe, colonne, rangee, cables=False):
    """Circuit d'un module EC30 posé sur ses picots (contrôle), câbles branchés à gauche et à droite en option."""
    x, y = trou(p, colonne, rangee)
    w, h = (n * p.grille_pas for n in entraxe)
    bord, depassement = p.module_bord
    z, ep = p.picot_collerette[1], p.pcb_epaisseur
    x0, x1 = x - bord - depassement, x + w + bord + depassement
    volume = boite(x0, y - bord, z, x1 - x0, h + 2 * bord, ep)
    volume -= [cylindre(x + i * w, y + k * h, z - 1, 3.1 / 2, ep + 2) for i in (0, 1) for k in (0, 1)]
    if cables:
        longueur, largeur, epaisseur = p.jacdac
        for debut in (x0 + p.jacdac_recouvrement - longueur, x1 - p.jacdac_recouvrement):
            volume += boite(debut, y + h / 2 - largeur / 2, z - epaisseur, longueur, largeur, ep + 2 * epaisseur)
    return volume


def eprouvette_trous_a_plat(p):
    """Essai des jeux : cinq trous de tige (1 à 5 encoches : 0 à 0,2 mm de jeu par côté), un pion et son trou.

    Les tiges s'essaient par la face imprimée sur le plateau (z = 0), comme sur la table.
    """
    t, k = p.table_epaisseur, p.chanfrein_tige
    piece = boite(0, 0, 0, 76, 24, t)
    for i in range(5):
        x = 8 + 12 * i
        r = p.picot_tige[0] / 2 + 0.05 * i
        piece -= [cylindre(x, 12, -1, r, t + 2), Pos(x, 12, 0) * tronc(0, r + k, r, k)]
        piece -= [boite(x - 4 + 2 * k, -1, -1, 1, 3, t + 2) for k in range(i + 1)]
    piece -= cylindre(68, 6, -1, p.pion[0] / 2 + p.jeu_pion, t + 2)
    return piece + cylindre(68, 17, t - 0.01, p.pion[0] / 2, p.pion[1] + 0.01)
