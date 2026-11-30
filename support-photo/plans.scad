// Plans cotés de la potence photo : cotes d'ajustement pour vérifier un tirage.
// Choisir la pièce avec `plan`, par exemple :
//   openscad -o plans/bras.svg -D 'plan="bras"' plans.scad
// (ou outils/plans.py, qui génère les trois plans en noir sur fond blanc)

plan = "bras";  // "bras" | "socle" | "poteau"

include <scad/parametres.scad>
include <scad/tete.scad>
include <scad/carte_contour.scad>
include <scad/carte.scad>
include <scad/potence_corps.scad>
include <scad/cotes.scad>

// --- Bras -----------------------------------------------------------------
z_bas_bras = z_appui_tete - plateau_epaisseur;   // dessous du plateau
coupe_bras_y = -95;                              // position de la coupe sous la vue de dessus

module plan_bras() {
    l = tete_largeur / 2 + jeu_tete;            // demi-largeur intérieure du logement
    x_bout = -objectif_depuis_bout + tete_rayon - tete_rayon - jeu_tete; // intérieur du bout arrondi
    y_ext = tete_largeur / 2 + jeu_tete + bord_epaisseur;

    // vue de dessus : silhouette et coupe juste au-dessus de la face d'appui (bords, plot)
    contour() projection() bras();
    contour() projection(cut = true) translate([0, 0, -(z_appui_tete + 1)]) bras();
    titre([-30, y_ext + 32], "Bras : vue de dessus (cotes en mm)");
    axe_optique();

    cote([45, -l], [45, l], 0.01, "logement_largeur");
    cote([x_bout, 0], [x_bord_patte + jeu_tete, 0], -(y_ext + 8), "logement_longueur");
    cote_diametre([0, 0], ouverture_anneau, 30, "ouverture_anneau");
    cote([0, 0], [x_trou, 0], y_ext + 14, "trou_patte_depuis_axe");
    cote([x_trou, -jonction_entraxe / 2], [x_trou, jonction_entraxe / 2], -(x_dos - x_trou + 8), "jonction_entraxe");
    cote([x_trou - reglage_patte - trou_diametre / 2, patte_decalage],
         [x_trou + reglage_patte + trou_diametre / 2, patte_decalage], 4, "trou_patte_longueur");

    // coupe A-A dans l'axe de la patte (y = patte_decalage), plateau posé à y = coupe_bras_y
    translate([0, coupe_bras_y]) {
        contour() translate([0, -z_bas_bras])
            projection(cut = true) rotate([-90, 0, 0]) translate([0, -patte_decalage, 0]) bras();
        titre([-30, bord_hauteur + plateau_epaisseur + 22], "Bras : coupe en long, dans l'axe de la patte");
        z_appui = plateau_epaisseur;
        cote([40, 0], [40, z_appui], 6, "plateau_epaisseur");
        cote([-(tete_rayon + jeu_tete + bord_epaisseur), z_appui],
             [-(tete_rayon + jeu_tete + bord_epaisseur), z_appui + bord_hauteur], 6, "bord_hauteur");
        cote([x_dos, z_appui], [x_dos, z_appui + plot_hauteur], -8, "plot_hauteur");
        cote([x_bord_patte + 6, z_appui + tete_epaisseur - patte_epaisseur_fenetre - jeu_sous_patte],
             [x_bord_patte + 6, z_appui], -4, "creux_sous_patte");
    }
}

// --- Socle ----------------------------------------------------------------
// point du repère local d'une rainure (origine, angle, point local) vers le repère de la potence
function rainure_point(origine, angle, p) =
    carte_point(origine + [p[0] * cos(angle) - p[1] * sin(angle), p[0] * sin(angle) + p[1] * cos(angle)]);

coupe_socle_y = -125;

module plan_socle() {
    x0 = -socle_xy[0] / 2;
    x1 = x_dos + socle_arriere;
    y0 = socle_xy[1] / 2;
    coins = [for (p = [carte_bbox[0], carte_bbox[1], [carte_bbox[0][0], carte_bbox[1][1]], [carte_bbox[1][0], carte_bbox[0][1]]])
        carte_point(p)];
    cx = [min([for (c = coins) c[0]]) - jeu_carte, max([for (c = coins) c[0]]) + jeu_carte];
    cy = [min([for (c = coins) c[1]]) - jeu_carte, max([for (c = coins) c[1]]) + jeu_carte];
    xe = [x_semelle - jeu_semelle, x_dos + jeu_semelle];
    ye = [patte_decalage - jonction_largeur / 2 - jeu_semelle, patte_decalage + jonction_largeur / 2 + jeu_semelle];

    // vue de dessus : silhouette et coupe à 0,8 mm sous le dessus (cuvette, rainures, empreinte, poche)
    contour() projection() socle();
    contour() projection(cut = true) translate([0, 0, 0.8]) socle();
    titre([x0, y0 + 30], "Socle : vue de dessus (cotes en mm)");

    cote([x0, -y0], [x1, -y0], -10, "socle_longueur");
    cote([x1, -y0], [x1, y0], -10, "socle_largeur");
    cote([cx[0], cy[1]], [cx[1], cy[1]], y0 - cy[1] + 8, "cuvette_largeur");
    cote([cx[0], cy[0]], [cx[0], cy[1]], cx[0] - x0 + 8, "cuvette_longueur");
    // rainures, mesurées perpendiculairement à leur axe
    wp = pince[1] / 2 + jeu_pince;
    cote(rainure_point(j8_gerber, j8_angle + 90, [14, -wp]), rainure_point(j8_gerber, j8_angle + 90, [14, wp]),
         -14, "rainure_j8");
    wj = jacdac[1] / 2 + jeu_jacdac;
    bj = -carte_bbox[0][0];
    cote(carte_point([-(bj + 10), jacdac_gerber[1][1] - wj]), carte_point([-(bj + 10), jacdac_gerber[1][1] + wj]),
         6, "rainure_jacdac");
    cote(rainure_point([0, 0], usb_angle, [-usb_largeur / 2, usb_rayon_depart + 12]),
         rainure_point([0, 0], usb_angle, [usb_largeur / 2, usb_rayon_depart + 12]), -6, "rainure_usb");
    // empreinte de la semelle du poteau et vis du pied
    cote([xe[0], ye[1]], [xe[1], ye[1]], 8, "empreinte_longueur");
    cote([xe[1], ye[0]], [xe[1], ye[1]], -(x1 - xe[1] + 4), "empreinte_largeur");
    axe_optique();
    cote([0, 0], [xe[0], 0], -(cy[1] - cy[0]) / 2 - 18, "axe_empreinte");
    cote([pied_vis[0][0], pied_vis[0][1]], [pied_vis[2][0], pied_vis[2][1]], -6, "vis_pied_entraxe_x");

    // coupe B-B en y = 0 : cuvette, creux et empreinte
    translate([0, coupe_socle_y]) {
        contour() projection(cut = true) rotate([-90, 0, 0]) socle();
        titre([x0, 12], "Socle : coupe en y = 0 (axe optique)");
        cote([x0, -socle_epaisseur], [x0, 0], 8, "socle_epaisseur");
        cote([0, -z_creux], [0, 0], -4, "creux");
        cote([cx[0], -pcb_epaisseur], [cx[0], 0], 6, "cuvette_profondeur");
        cote([xe[1] - 4, -empreinte_profondeur], [xe[1] - 4, 0], -4, "empreinte_profondeur");
    }
}

// --- Poteau ---------------------------------------------------------------
module plan_poteau() {
    z_haut = z_appui_tete - plateau_epaisseur;
    xs = [x_semelle, x_dos];
    ys = [patte_decalage - jonction_largeur / 2, patte_decalage + jonction_largeur / 2];
    // vue de côté (XZ), semelle en bas
    contour() translate([0, -z_semelle]) projection() rotate([-90, 0, 0]) poteau();
    titre([xs[0] - 20, z_haut - z_semelle + 12], "Poteau : vue de côté (mm)");
    cote([xs[1], 0], [xs[1], z_haut - z_semelle], -8, "poteau_hauteur");
    cote([xs[0], 0], [xs[0], semelle_epaisseur], 8, "semelle_epaisseur");

    // semelle coupée à 1 mm du dessous : vis du pied ; dessus coupé à 1 mm du haut : vis de jonction
    dx = 105;
    translate([dx, 0]) {
        contour() translate([0, -ys[0]]) projection(cut = true) translate([0, 0, -(z_semelle + 1)]) poteau();
        titre([xs[0], jonction_largeur + 12], "Semelle : coupe à 1 mm du dessous");
        cote([xs[0], 0], [xs[1], 0], -8, "semelle_longueur");
        cote([xs[1], 0], [xs[1], jonction_largeur], -8, "semelle_largeur");
        cote([pied_vis[0][0], pied_vis[0][1] - ys[0]], [pied_vis[1][0], pied_vis[1][1] - ys[0]], 6, "vis_pied_entraxe_y");
    }
    translate([dx, 75]) {
        contour() translate([0, -ys[0]]) projection(cut = true) translate([0, 0, -(z_haut - 1)]) poteau();
        titre([xs[0], jonction_largeur + 12], "Dessus du poteau : coupe à 1 mm du haut");
        cote([x_trou, jonction_largeur / 2 - jonction_entraxe / 2], [x_trou, jonction_largeur / 2 + jonction_entraxe / 2],
             -(x_dos - x_trou + 6), "jonction_entraxe");
        cote([x_montant, jonction_largeur], [x_trou, jonction_largeur], 5, "jonction_depuis_avant");
    }
}

if (plan == "essai") {
    // sert aux tests du module de cotation
    cote([0, 0], [12.345, 0], 5, "essai");
} else if (plan == "bras") {
    plan_bras();
} else if (plan == "socle") {
    plan_socle();
} else if (plan == "poteau") {
    plan_poteau();
} else {
    assert(false, str("plan inconnu : ", plan));
}
