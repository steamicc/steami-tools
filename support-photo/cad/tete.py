"""Bras : empreinte de la tête de caméra (scad/tete.scad).

Plateau, bords, ouverture de l'anneau, plot sous la patte avec trou M5 et logement d'écrou (ouvert
sur +X), et deux trous M5 pour fixer le bras sur le montant.
"""

from build123d import Align, Circle, Kind, Pos, Rectangle, offset

from cad.formes import boite, cylindre, ecrou_balaye, oblong, plaque
from cad.verifications import verifier_potence

MIN2 = (Align.MIN, Align.MIN)


def rectangle(x, y, dx, dy):
    """Rectangle de coin (x, y), comme square() d'OpenSCAD."""
    return Pos(x, y) * Rectangle(dx, dy, align=MIN2)


def corps_face(p):
    """Contour du corps, vu de dessus, objectif à l'origine.

    OpenSCAD fait le hull du bout arrondi et du rectangle ; l'union est identique parce que le cercle a pour
    diamètre la largeur du rectangle et son centre sur le bord gauche (tete_rayon = tete_largeur / 2).
    """
    centre = -p.objectif_depuis_bout + p.tete_rayon
    return Pos(centre, 0) * Circle(p.tete_rayon) + rectangle(
        centre, -p.tete_largeur / 2, p.x_bord_patte - centre, p.tete_largeur
    )


def plot_face(p):
    """Emprise du plot sous la patte (au-delà de la fenêtre du câble)."""
    return rectangle(p.x_montant, p.patte_decalage - p.jonction_largeur / 2,
                     p.x_bout_patte + p.bord_epaisseur - p.x_montant, p.jonction_largeur)


def bras(p):
    """Bras en place dans la potence."""
    verifier_potence(p)
    z_bas = p.z_appui_tete - p.plateau_epaisseur
    exterieur = offset(corps_face(p), p.jeu_tete + p.bord_epaisseur, kind=Kind.ARC)
    pont = rectangle(p.x_bord_patte, p.patte_decalage - p.patte_largeur / 2 - p.bord_epaisseur,
                     p.x_montant - p.x_bord_patte + 0.01, p.patte_largeur + 2 * p.bord_epaisseur)
    # plateau sous le corps, prolongé jusqu'au plot
    piece = plaque(exterieur + plot_face(p) + pont, z_bas, p.plateau_epaisseur)
    # bords autour du corps
    piece += plaque(exterieur - offset(corps_face(p), p.jeu_tete, kind=Kind.ARC), p.z_appui_tete, p.bord_hauteur)
    # plot sous la patte
    piece += plaque(plot_face(p), z_bas, p.z_plot - z_bas)
    # plateau creusé sous la partie épaisse de la patte (jeu_sous_patte au moins, même sans cale)
    piece -= boite(p.x_bord_patte, p.patte_decalage - p.patte_largeur / 2 - p.jeu_tete,
                   p.z_appui_tete + p.tete_epaisseur - p.patte_epaisseur_fenetre - p.jeu_sous_patte,
                   p.fenetre_patte + p.jeu_fenetre, p.patte_largeur + 2 * p.jeu_tete, p.jeu_sous_patte + 1)
    # ouverture de l'anneau lumineux
    piece -= cylindre(0, 0, z_bas - 1, p.ouverture_anneau / 2, p.plateau_epaisseur + 2)
    # passage du câble : bord ouvert au droit de la patte
    piece -= boite(p.x_bord_patte - 1, p.patte_decalage - p.patte_largeur / 2 - 2, p.z_appui_tete,
                   p.jeu_tete + p.bord_epaisseur + 2, p.patte_largeur + 4, p.bord_hauteur + 1)
    # passage du câble vers le bas, sous la fenêtre de la patte
    piece -= boite(p.x_bord_patte + p.jeu_tete + p.bord_epaisseur, p.patte_decalage - p.cable_passage / 2, z_bas - 1,
                   p.fenetre_patte - p.jeu_tete - p.bord_epaisseur - 3, p.cable_passage, p.plateau_epaisseur + 2)
    # trou de vis, traversant
    piece -= Pos(p.x_trou, p.patte_decalage, z_bas - 1) * oblong(2 * p.reglage_patte, p.trou_diametre, p.z_plot - z_bas + 2)
    # trous des vis de jonction avec le montant
    for dy in (-p.jonction_entraxe / 2, p.jonction_entraxe / 2):
        x, y = p.x_trou, p.patte_decalage + dy
        piece -= cylindre(x, y, z_bas - 1, p.trou_diametre / 2, p.z_plot - z_bas + 2)
        piece -= cylindre(x, y, p.z_plot - p.jonction_lamage[1], p.jonction_lamage[0] / 2, p.jonction_lamage[1] + 1)
    # logement d'écrou, ouvert vers le bout du plot (+X)
    piece -= Pos(p.x_trou - p.reglage_patte, p.patte_decalage, p.z_ecrou_patte) * ecrou_balaye(
        p.ecrou_plats + p.jeu_ecrou, p.ecrou_epaisseur + p.jeu_ecrou)
    return piece


def bras_a_plat(p):
    """Bras posé à plat (sert aussi de gabarit d'essai), dessous du plateau à z = 0."""
    return Pos(0, 0, -(p.z_appui_tete - p.plateau_epaisseur)) * bras(p)
