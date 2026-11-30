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

if (plan == "essai") {
    // sert aux tests du module de cotation
    cote([0, 0], [12.345, 0], 5, "essai");
} else {
    assert(false, str("plan inconnu : ", plan));
}
