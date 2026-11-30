"""Potence assemblée et champ de la caméra (scad/potence_corps.scad)."""

from build123d import Pos, Rectangle, loft

from cad import poteau, socle, support, tete
from cad.verifications import verifier_potence


def verifier(p):
    """Toutes les assertions de la potence, sans construire de pièce."""
    verifier_potence(p)


def potence(p):
    """Socle, support V1c, poteau et bras, en place."""
    return socle.socle(p) + support.support_v1c(p) + poteau.poteau(p) + tete.bras(p)


def champ(p):
    """Pyramide de vision : sommet sur l'objectif le plus haut, base = champ au sol (à z = 0,01)."""
    base = Pos(0, 0, 0.01) * Rectangle(*p.champ_xy)
    sommet = Pos(0, 0, p.z_champ) * Rectangle(0.01, 0.01)
    return loft([base, sommet])
