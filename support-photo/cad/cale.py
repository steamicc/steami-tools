"""Cale de hauteur (scad/cale.scad) : une plaque au contour du corps (ouverte sur l'anneau), glissée entre
l'empreinte et la tête, et une rondelle de même épaisseur sous la patte."""

from build123d import Circle, Kind, Pos, offset

from cad.formes import plaque
from cad.tete import corps_face
from cad.verifications import verifier_potence


def cale(p):
    """Cale d'épaisseur cale_epaisseur, posée à plat (z de 0 à cale_epaisseur)."""
    verifier_potence(p)
    if p.cale_epaisseur <= 0:
        raise ValueError("épaisseur de cale nulle : choisir cale_epaisseur entre 1 et 5 mm")
    plaque_corps = offset(corps_face(p), p.jeu_tete - 0.3, kind=Kind.ARC) - Circle(p.ouverture_anneau / 2)
    # rondelle de la patte, posée à côté
    rondelle = Pos(p.x_bord_patte + 25, -p.tete_largeur / 2 - 12) * (Circle(5) - Circle(p.trou_diametre / 2))
    return plaque(plaque_corps + rondelle, 0, p.cale_epaisseur)
