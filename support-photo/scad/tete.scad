// Empreinte de la tête de caméra : plateau, bords, ouverture de l'anneau,
// plot sous la patte avec trou M5 et logement d'écrou (ouvert sur +X),
// et deux trous M5 pour fixer le bras sur le montant.
// Nécessite parametres.scad.

assert(bord_hauteur - cale_epaisseur >= 4, "bord trop bas : la cale ne laisse pas 4 mm de bord autour de la tête");
assert(
    vis_longueur >= patte_epaisseur - patte_lamage + cale_epaisseur + ecrou_profondeur + ecrou_epaisseur + 1,
    "vis trop courte : elle doit dépasser de l'écrou d'au moins 1 mm"
);

// Contour du corps, vu de dessus, objectif à l'origine.
module corps_2d() {
    centre = -objectif_depuis_bout + tete_rayon;
    hull() {
        translate([centre, 0]) circle(r = tete_rayon);
        translate([centre, -tete_largeur / 2]) square([x_bord_patte - centre, tete_largeur]);
    }
}

// Emprise du plot sous la patte (au-delà de la fenêtre du câble).
module plot_2d() {
    x0 = x_montant;
    translate([x0, patte_decalage - jonction_largeur / 2])
        square([x_bout_patte + bord_epaisseur - x0, jonction_largeur]);
}

module ecrou_m5() {
    cylinder(d = (ecrou_plats + jeu_ecrou) / cos(30), h = ecrou_epaisseur + jeu_ecrou, $fn = 6);
}

module empreinte_tete() {
    z_bas = z_appui_tete - plateau_epaisseur;
    difference() {
        union() {
            // plateau sous le corps, prolongé jusqu'au plot
            translate([0, 0, z_bas]) linear_extrude(plateau_epaisseur) {
                offset(r = jeu_tete + bord_epaisseur) corps_2d();
                plot_2d();
                translate([x_bord_patte, patte_decalage - patte_largeur / 2 - bord_epaisseur])
                    square([x_montant - x_bord_patte + 0.01, patte_largeur + 2 * bord_epaisseur]);
            }
            // bords autour du corps
            translate([0, 0, z_appui_tete]) linear_extrude(bord_hauteur) difference() {
                offset(r = jeu_tete + bord_epaisseur) corps_2d();
                offset(r = jeu_tete) corps_2d();
            }
            // plot sous la patte
            translate([0, 0, z_bas]) linear_extrude(z_plot - z_bas) plot_2d();
        }
        // plateau creusé sous la partie épaisse de la patte (jeu_sous_patte au moins, même sans cale)
        translate([x_bord_patte, patte_decalage - patte_largeur / 2 - jeu_tete,
                   z_appui_tete + tete_epaisseur - patte_epaisseur_fenetre - jeu_sous_patte])
            cube([fenetre_patte + jeu_fenetre, patte_largeur + 2 * jeu_tete, jeu_sous_patte + 1]);
        // ouverture de l'anneau lumineux
        translate([0, 0, z_bas - 1]) cylinder(d = ouverture_anneau, h = plateau_epaisseur + 2);
        // passage du câble : bord ouvert au droit de la patte
        translate([x_bord_patte - 1, patte_decalage - patte_largeur / 2 - 2, z_appui_tete])
            cube([jeu_tete + bord_epaisseur + 2, patte_largeur + 4, bord_hauteur + 1]);
        // passage du câble vers le bas, sous la fenêtre de la patte
        translate([x_bord_patte + jeu_tete + bord_epaisseur, patte_decalage - cable_passage / 2, z_bas - 1])
            cube([fenetre_patte - jeu_tete - bord_epaisseur - 3, cable_passage, plateau_epaisseur + 2]);
        // trou de vis, traversant
        hull() for (dx = [-reglage_patte, reglage_patte])
            translate([x_trou + dx, patte_decalage, z_bas - 1]) cylinder(d = trou_diametre, h = z_plot - z_bas + 2);
        // trous des vis de jonction avec le montant
        for (dy = [-jonction_entraxe / 2, jonction_entraxe / 2])
            translate([x_trou, patte_decalage + dy, z_bas - 1]) {
                cylinder(d = trou_diametre, h = z_plot - z_bas + 2);
                translate([0, 0, z_plot - z_bas + 1 - jonction_lamage[1]])
                    cylinder(d = jonction_lamage[0], h = jonction_lamage[1] + 1);
            }
        // logement d'écrou, ouvert vers le bout du plot (+X)
        translate([x_trou - reglage_patte, patte_decalage, z_ecrou_patte])
            ecrou_balaye(ecrou_plats + jeu_ecrou, ecrou_epaisseur + jeu_ecrou);
    }
}

// Écrou M5 (plats face à ±Y) balayé de l'axe vers +X : sert aux contrôles.
module ecrou_balaye(plats, h) {
    hull() for (dx = [0, 40]) translate([dx, 0, 0]) cylinder(d = plats / cos(30), h = h, $fn = 6);
}
