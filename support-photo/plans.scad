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

if (plan == "essai") {
    // sert aux tests du module de cotation
    cote([0, 0], [12.345, 0], 5, "essai");
} else if (plan == "bras") {
    plan_bras();
} else {
    assert(false, str("plan inconnu : ", plan));
}
