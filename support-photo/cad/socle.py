"""Socle commun (scad/potence_corps.scad) : logement du support, pions, repères, batterie, empreinte du poteau."""

import math

from build123d import Pos

from cad.formes import boite, cylindre, plaque
from cad.poteau import semelle_face
from cad.support import batterie_tunnel, verifier_support


def verifier_socle(p):
    """Assertions de scad/potence_corps.scad pour le socle : lève ValueError avec le même message."""
    verifier_support(p)
    if p.socle_epaisseur < p.support_epaisseur + p.fond_epaisseur:
        raise ValueError("support trop épais pour le socle")
    aimant = p.carte_point(p.magnetometre_gerber)
    if min(math.dist(v, aimant) for v in p.pied_vis) < p.magnetometre_distance:
        raise ValueError("vis trop près du magnétomètre")
    if p.socle_xy[0] < p.champ_xy[0] or p.socle_xy[1] < p.champ_xy[1]:
        raise ValueError("le socle ne couvre pas le champ")
    minimum = (p.plot_hauteur + p.plateau_epaisseur - p.jonction_lamage[1] + p.jonction_ecrou_profondeur
               + p.ecrou_epaisseur + 1)
    if p.vis_longueur < minimum:
        raise ValueError("vis de jonction trop courte")
    if p.x_montant - p.nervure[0] <= p.champ_xy[0] / 2:
        raise ValueError("montant ou renforts dans le champ")
    if p.x_semelle - p.jeu_semelle <= p.champ_xy[0] / 2:
        raise ValueError("semelle du poteau dans le champ")
    demi = ((p.boussole / 2, p.boussole / 2), (p.niveau[0] / 2, p.niveau[1] / 2))
    for i in (0, 1):
        dans_image = (abs(p.reperes_x[i]) + demi[i][0] <= p.image_reelle[0] / 2
                      and p.reperes_y - demi[i][1] >= -p.image_reelle[1] / 2)
        if not dans_image:
            raise ValueError("repère hors de l'image (cale nominale de 3 mm)")
        if p.reperes_y + demi[i][1] + p.jeu_repere > p.logement[0][1]:
            raise ValueError("repère sur le logement du support")
    if not (p.empreinte_profondeur < p.semelle_epaisseur and p.empreinte_profondeur <= p.socle_epaisseur - 8):
        raise ValueError("empreinte de la semelle trop profonde")
    bp, b = p.batterie_position, p.batterie
    if not (p.patte_decalage + p.jonction_largeur / 2 + p.jeu_semelle + 2 <= bp[1]
            or bp[1] + b[1] + 2 + 2 <= p.patte_decalage - p.jonction_largeur / 2 - p.jeu_semelle
            or p.x_semelle - p.jeu_semelle - 2 >= bp[0] + b[0] + 2):
        raise ValueError("empreinte de la semelle sur la poche de batterie")
    entree = (10, bp[1] + b[1] / 2 + 1)
    if math.dist(entree, p.carte_point((0, p.carte_bbox[0][1]))) > 25:
        raise ValueError("fil de batterie trop court : le tunnel ne part pas du bout micro:bit de la carte")
    if p.vis_pied_longueur < p.z_ecrou_pied + p.ecrou_epaisseur + p.jeu_ecrou + 1 - p.z_tete_vis_pied:
        raise ValueError("vis du pied trop courte")
    if p.z_tete_vis_pied + p.vis_pied_longueur + 1 > p.z_semelle - 1 + p.pied_trou_profondeur:
        raise ValueError("trou du pied trop court pour la vis")
    if p.z_tete_vis_pied + p.vis_pied_longueur + 2 >= p.z_ecrou_jonction:
        raise ValueError("vis du pied trop longue")


def repere(p, i, e, z_bas, h):
    """Repère i (0 : boussole, 1 : niveau), élargi de e, de z = z_bas sur la hauteur h."""
    if i == 0:
        return cylindre(p.reperes_x[0], p.reperes_y, z_bas, p.boussole / 2 + e, h)
    lx, ly = p.niveau
    return boite(p.reperes_x[1] - lx / 2 - e, p.reperes_y - ly / 2 - e, z_bas, lx + 2 * e, ly + 2 * e, h)


def reperes_creux(p):
    """Creux des repères, de reperes_profondeur sous le dessus du socle (aussi profonds que les objets)."""
    prof = p.reperes_profondeur
    return repere(p, 0, p.jeu_repere, -prof[0], prof[0] + 1) + repere(p, 1, p.jeu_repere, -prof[1], prof[1] + 1)


def reperes_poses(p):
    """Repères posés au fond de leurs creux (objets nominaux)."""
    prof = p.reperes_profondeur
    return repere(p, 0, 0, -prof[0], p.reperes_hauteur[0]) + repere(p, 1, 0, -prof[1], p.reperes_hauteur[1])


def socle(p):
    """Socle commun, dessus à z = 0."""
    verifier_socle(p)
    (lx0, ly0), (lx1, ly1) = p.logement
    bloc = boite(-p.socle_xy[0] / 2, -p.socle_xy[1] / 2, -p.socle_epaisseur,
                 p.x_dos + p.socle_arriere + p.socle_xy[0] / 2, p.socle_xy[1], p.socle_epaisseur)
    bloc -= boite(lx0, ly0, -p.support_epaisseur, lx1 - lx0, ly1 - ly0, p.support_epaisseur + 1)
    bp, b = p.batterie_position, p.batterie
    bloc -= boite(bp[0], bp[1], -(b[2] + 1), b[0] + 2, b[1] + 2, b[2] + 2)
    bloc -= batterie_tunnel(p)
    bloc -= reperes_creux(p)
    # empreinte de la semelle du poteau
    bloc -= plaque(semelle_face(p, p.jeu_semelle), p.z_semelle, p.empreinte_profondeur + 1)
    # vis du poteau, têtes dans des lamages par le dessous
    for x, y in p.pied_vis:
        bloc -= cylindre(x, y, -p.socle_epaisseur - 1, p.trou_diametre / 2, p.socle_epaisseur + 2)
        bloc -= cylindre(x, y, -p.socle_epaisseur - 1, p.pied_lamage[0] / 2, p.pied_lamage[1] + 1)
    # pions de placement du support, sur le fond du logement
    for x, y in p.pions:
        bloc += cylindre(x, y, -p.support_epaisseur - 0.01, p.pion[0] / 2, p.pion[1] + 0.01)
    return bloc


def socle_a_plat(p):
    """Socle pour l'impression, dessus vers le haut, dessous à z = 0."""
    return Pos(0, 0, p.socle_epaisseur) * socle(p)
