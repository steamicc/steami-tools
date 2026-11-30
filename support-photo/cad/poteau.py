"""Poteau (scad/potence_corps.scad) : semelle emboîtée dans le socle, montant, nervures, vis et écrous."""

from build123d import Axis, Kind, Plane, Polygon, Pos, RectangleRounded, chamfer, extrude, offset

from cad.formes import Align, boite, cylindre, ecrou_balaye, oblong
from cad.verifications import verifier_potence


def semelle_face(p, agrandi=0):
    """Emprise de la semelle (montant + nervures), arêtes verticales arrondies, agrandie de `agrandi`."""
    longueur = p.x_dos - p.x_semelle + 2 * agrandi
    largeur = p.jonction_largeur + 2 * agrandi
    face = RectangleRounded(longueur, largeur, p.semelle_rayon + agrandi, align=(Align.MIN, Align.MIN))
    return Pos(p.x_semelle - agrandi, p.patte_decalage - p.jonction_largeur / 2 - agrandi) * face


def semelle_bande(p, dehors, dedans, z, h):
    """Bande autour du bord de la semelle (de dedans à l'intérieur à dehors à l'extérieur), de z à z + h."""
    exterieur = offset(semelle_face(p), dehors, kind=Kind.INTERSECTION)
    interieur = offset(semelle_face(p), -dedans, kind=Kind.INTERSECTION)
    return Pos(0, 0, z) * extrude(exterieur - interieur, amount=h)


def montant(p):
    z_haut = p.z_appui_tete - p.plateau_epaisseur  # dessous du bras
    z_dessus_semelle = p.z_semelle + p.semelle_epaisseur
    y0 = p.patte_decalage - p.jonction_largeur / 2
    # semelle, chanfreinée en bas pour que la première couche écrasée ne bloque pas dans l'empreinte
    semelle = Pos(0, 0, p.z_semelle) * extrude(semelle_face(p), amount=p.semelle_epaisseur)
    semelle = chamfer(semelle.edges().group_by(Axis.Z)[0], p.semelle_chanfrein)
    corps = semelle + boite(p.x_montant, y0, z_dessus_semelle - 0.01, p.x_dos - p.x_montant, p.jonction_largeur,
                            z_haut - z_dessus_semelle + 0.01)
    # renforts triangulaires côté carte, posés sur la semelle
    longueur, hauteur, e = p.nervure
    triangle = Polygon((0.01, 0), (-longueur, 0), (0.01, hauteur), align=None)
    for dy in (-p.jonction_largeur / 2, p.jonction_largeur / 2 - e):
        y = p.patte_decalage + dy
        # triangle dans Plane.XZ (x local -> X, y local -> Z) ; avec ce sens de parcours, l'extrusion part
        # vers +Y et couvre [y, y + e] (inverser les sommets l'enverrait vers -Y, le test d'équivalence le voit)
        corps += Pos(p.x_montant, y, z_dessus_semelle - 0.01) * extrude(Plane.XZ * triangle, amount=e)
    # dégagement pour le bout de la vis de la patte
    corps -= Pos(p.x_trou, p.patte_decalage, z_haut - 15) * oblong(2 * p.reglage_patte, p.trou_diametre + 1, 16)
    # vis de jonction : trou et écrou captif (fente ouverte vers l'arrière, +X)
    for dy in (-p.jonction_entraxe / 2, p.jonction_entraxe / 2):
        x, y = p.x_trou, p.patte_decalage + dy
        corps -= cylindre(x, y, z_haut - 30, p.trou_diametre / 2, 31)
        corps -= Pos(x, y, p.z_ecrou_jonction) * ecrou_balaye(p.ecrou_plats + p.jeu_ecrou, p.ecrou_epaisseur + p.jeu_ecrou)
    return corps


def poteau(p):
    """Poteau en place dans la potence (semelle au fond de l'empreinte, à z = z_semelle)."""
    verifier_potence(p)
    corps = montant(p)
    for x, y in p.pied_vis:
        # trou borgne, de profondeur fixe : le poteau ne dépend pas de l'épaisseur du socle
        corps -= cylindre(x, y, p.z_semelle - 1, p.trou_diametre / 2, p.pied_trou_profondeur)
        # écrou captif, glissé depuis la face latérale la plus proche avant la pose
        angle = 90 if y > p.patte_decalage else -90
        corps -= Pos(x, y, p.z_ecrou_pied) * ecrou_balaye(p.ecrou_plats + p.jeu_ecrou, p.ecrou_epaisseur + p.jeu_ecrou, angle)
    return corps


def poteau_a_plat(p):
    """Poteau pour l'impression, debout sur sa semelle, dessous à z = 0."""
    return Pos(0, 0, p.empreinte_profondeur) * poteau(p)
