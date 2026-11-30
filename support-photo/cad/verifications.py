"""Assertions de la potence (scad/tete.scad puis scad/potence_corps.scad), communes à toutes les pièces."""

import math


def verifier_potence(p):
    """Assertions de scad/tete.scad puis de scad/potence_corps.scad, dans le même ordre : lèvent ValueError
    avec le même message.

    Comme en OpenSCAD, elles s'appliquent à toutes les pièces de la potence.
    """
    # scad/tete.scad, inclus avant potence_corps.scad
    if p.bord_hauteur - p.cale_epaisseur < 4:
        raise ValueError("bord trop bas : la cale ne laisse pas 4 mm de bord autour de la tête")
    if p.vis_longueur < p.patte_epaisseur - p.patte_lamage + p.cale_epaisseur + p.ecrou_profondeur + p.ecrou_epaisseur + 1:
        raise ValueError("vis trop courte : elle doit dépasser de l'écrou d'au moins 1 mm")
    # scad/potence_corps.scad
    if p.support_epaisseur < p.z_creux + 2:
        raise ValueError("creux sous la carte trop profond pour le support")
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
    if max(c[0] for c in p.cuvette_coins) + p.jeu_carte + 2 > p.logement_x_max - p.jeu_support:
        raise ValueError("logement trop étroit pour la cuvette de la V1c")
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
