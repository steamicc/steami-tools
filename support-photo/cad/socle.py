"""Socle commun (scad/potence_corps.scad) : logement du support, pions, repères, batterie, empreinte du poteau."""

from build123d import Pos

from cad.formes import boite, cylindre, plaque
from cad.poteau import semelle_face
from cad.support import batterie_tunnel
from cad.verifications import verifier_potence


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
    verifier_potence(p)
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
