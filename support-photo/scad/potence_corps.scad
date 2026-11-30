// Socle, poteau (semelle + montant) et assemblage. Nécessite parametres.scad, tete.scad, carte.scad.

assert(support_epaisseur >= z_creux + 2, "creux sous la carte trop profond pour le support");
assert(socle_epaisseur >= support_epaisseur + fond_epaisseur, "support trop épais pour le socle");

// Logement du support interchangeable : ouvert côtés -X et +Y, bas à 2 mm sous la cuvette de la V1c.
cuvette_coins = [for (p = [carte_bbox[0], carte_bbox[1], [carte_bbox[0][0], carte_bbox[1][1]], [carte_bbox[1][0], carte_bbox[0][1]]])
    carte_point(p)];
cuvette_y_min = min([for (c = cuvette_coins) c[1]]) - jeu_carte;
logement = [[-socle_xy[0] / 2 - 1, cuvette_y_min - 2], [logement_x_max, socle_xy[1] / 2 + 1]];
pions = [for (x = [5, -50]) [x, logement[0][1] + 2.5]];   // pion 1 : trou rond ; pion 2 : boutonnière

// Aucune vis métallique près du magnétomètre : elle fausserait sa calibration.
assert(min([for (p = pied_vis) norm(p - carte_point(magnetometre_gerber))]) >= magnetometre_distance,
       "vis trop près du magnétomètre");

   // pion 1 : trou rond ; pion 2 : boutonnière

assert(socle_xy[0] >= champ_xy[0] && socle_xy[1] >= champ_xy[1], "le socle ne couvre pas le champ");
assert(
    vis_longueur >= plot_hauteur + plateau_epaisseur - jonction_lamage[1] + jonction_ecrou_profondeur + ecrou_epaisseur + 1,
    "vis de jonction trop courte"
);
assert(x_montant - nervure[0] > champ_xy[0] / 2, "montant ou renforts dans le champ");
assert(x_semelle - jeu_semelle > champ_xy[0] / 2, "semelle du poteau dans le champ");

// Image réelle à la hauteur nominale (reperes_cadrage), sans marge : les repères doivent y être entiers.
// Fixe : une correction de hauteur ne change que le poteau, pas le socle.
image_reelle_sol = champ_ref * reperes_cadrage / champ_ref_distance;
image_reelle = capteur_rotation == 90 ? [image_reelle_sol[1], image_reelle_sol[0]] : image_reelle_sol;
reperes_y = (logement[0][1] - image_reelle[1] / 2) / 2;     // milieu de la bande du bas
// demi-étendues des repères (objets nominaux) : boussole, niveau
reperes_demi = [[boussole / 2, boussole / 2], [niveau[0] / 2, niveau[1] / 2]];
for (i = [0, 1]) {
    assert(abs(reperes_x[i]) + reperes_demi[i][0] <= image_reelle[0] / 2
           && reperes_y - reperes_demi[i][1] >= -image_reelle[1] / 2,
           "repère hors de l'image (cale nominale de 3 mm)");
    assert(reperes_y + reperes_demi[i][1] + jeu_repere <= logement[0][1], "repère sur le logement du support");
}

assert(max([for (c = cuvette_coins) c[0]]) + jeu_carte + 2 <= logement_x_max - jeu_support,
       "logement trop étroit pour la cuvette de la V1c");
assert(empreinte_profondeur < semelle_epaisseur && empreinte_profondeur <= socle_epaisseur - 8,
       "empreinte de la semelle trop profonde");
assert(
    patte_decalage + jonction_largeur / 2 + jeu_semelle + 2 <= batterie_position[1]
        || batterie_position[1] + batterie[1] + 2 + 2 <= patte_decalage - jonction_largeur / 2 - jeu_semelle
        || x_semelle - jeu_semelle - 2 >= batterie_position[0] + batterie[0] + 2,
    "empreinte de la semelle sur la poche de batterie"
);
// le fil de batterie (13 cm) sort sous la carte au bout du connecteur micro:bit : l'entrée du tunnel doit en être proche
assert(
    norm([10, batterie_position[1] + batterie[1] / 2 + 1] - carte_point([0, carte_bbox[0][1]])) <= 25,
    "fil de batterie trop court : le tunnel ne part pas du bout micro:bit de la carte"
);
assert(
    vis_pied_longueur >= z_ecrou_pied + ecrou_epaisseur + jeu_ecrou + 1 - z_tete_vis_pied,
    "vis du pied trop courte"
);
assert(
    z_tete_vis_pied + vis_pied_longueur + 1 <= z_semelle - 1 + pied_trou_profondeur,
    "trou du pied trop court pour la vis"
);
assert(
    z_tete_vis_pied + vis_pied_longueur + 2 < z_ecrou_jonction,
    "vis du pied trop longue"
);

module socle_bloc() {
    translate([-socle_xy[0] / 2, -socle_xy[1] / 2, -socle_epaisseur])
        cube([x_dos + socle_arriere + socle_xy[0] / 2, socle_xy[1], socle_epaisseur]);
}

// Emprise de la semelle du poteau (montant + nervures), arêtes verticales arrondies.
module semelle_2d() {
    translate([x_semelle, patte_decalage - jonction_largeur / 2])
        offset(r = semelle_rayon) offset(delta = -semelle_rayon)
            square([x_dos - x_semelle, jonction_largeur]);
}

module montant() {
    z_haut = z_appui_tete - plateau_epaisseur;   // dessous du bras
    z_dessus_semelle = z_semelle + semelle_epaisseur;
    difference() {
        union() {
            // semelle, chanfreinée en bas pour que la première couche écrasée ne bloque pas dans l'empreinte
            hull() {
                translate([0, 0, z_semelle]) linear_extrude(0.01) offset(delta = -semelle_chanfrein) semelle_2d();
                translate([0, 0, z_semelle + semelle_chanfrein])
                    linear_extrude(semelle_epaisseur - semelle_chanfrein) semelle_2d();
            }
            // le montant part du dessus de la semelle : ses coins vifs ne débordent pas de l'empreinte
            translate([x_montant, patte_decalage - jonction_largeur / 2, z_dessus_semelle - 0.01])
                cube([x_dos - x_montant, jonction_largeur, z_haut - z_dessus_semelle + 0.01]);
            // renforts triangulaires côté carte, posés sur la semelle
            for (dy = [-jonction_largeur / 2, jonction_largeur / 2 - nervure[2]])
                translate([x_montant, patte_decalage + dy, z_dessus_semelle - 0.01]) rotate([90, 0, 0]) mirror([0, 0, 1])
                    linear_extrude(nervure[2])
                        polygon([[0.01, 0], [-nervure[0], 0], [0.01, nervure[1]]]);
        }
        // dégagement pour le bout de la vis de la patte
        hull() for (dx = [-reglage_patte, reglage_patte])
            translate([x_trou + dx, patte_decalage, z_haut - 15]) cylinder(d = trou_diametre + 1, h = 16);
        // vis de jonction : trou et écrou captif (fente ouverte vers l'arrière, +X)
        for (dy = [-jonction_entraxe / 2, jonction_entraxe / 2])
            translate([x_trou, patte_decalage + dy, 0]) {
                translate([0, 0, z_haut - 30]) cylinder(d = trou_diametre, h = 31);
                translate([0, 0, z_ecrou_jonction]) ecrou_balaye(ecrou_plats + jeu_ecrou, ecrou_epaisseur + jeu_ecrou);
            }
    }
}

module batterie_tunnel() {
    // tunnel du fil, depuis le creux sous la carte (support) jusqu'à la poche (socle)
    translate([10, batterie_position[1] + batterie[1] / 2 + 1 - tunnel[0] / 2, -z_creux])
        cube([batterie_position[0] - 10 + 1, tunnel[0], tunnel[1]]);
}

module batterie_logement() {
    translate([batterie_position[0], batterie_position[1], -(batterie[2] + 1)])
        cube([batterie[0] + 2, batterie[1] + 2, batterie[2] + 2]);
    batterie_tunnel();
}

// Support V1c « banc » : plaque du logement portant la cuvette de la carte, posée sur les pions.
module support_v1c() {
    x0 = -socle_xy[0] / 2;
    y0 = logement[0][1] + jeu_support;
    difference() {
        translate([x0, y0, -support_epaisseur])
            cube([logement_x_max - jeu_support - x0, socle_xy[1] / 2 - y0, support_epaisseur]);
        cuvette();
        batterie_tunnel();
        // pion 1 : trou rond ; pion 2 : boutonnière selon X
        for (i = [0, 1]) translate([pions[i][0], pions[i][1], -support_epaisseur - 1])
            hull() for (dx = i == 0 ? [0] : [-boutonniere, boutonniere])
                translate([dx, 0, 0]) cylinder(d = pion[0] + 2 * jeu_pion, h = pion[1] + 1.2);
    }
}

// Repère i (0 : boussole, 1 : niveau), élargi de e, de z = z_bas sur la hauteur h.
module repere(i, e, z_bas, h) {
    if (i == 0) translate([reperes_x[0], reperes_y, z_bas]) cylinder(d = boussole + 2 * e, h = h);
    else translate([reperes_x[1] - niveau[0] / 2 - e, reperes_y - niveau[1] / 2 - e, z_bas])
        cube([niveau[0] + 2 * e, niveau[1] + 2 * e, h]);
}

// Creux des repères, de reperes_profondeur sous le dessus du socle.
module reperes_creux() {
    for (i = [0, 1]) repere(i, jeu_repere, -reperes_profondeur[i], reperes_profondeur[i] + 1);
}

// Repères posés au fond de leurs creux (objets nominaux).
module reperes_poses() {
    for (i = [0, 1]) repere(i, 0, -reperes_profondeur[i], reperes_hauteur[i]);
}

module socle() {
    // pions de placement du support, sur le fond du logement
    for (p = pions) translate([p[0], p[1], -support_epaisseur - 0.01]) cylinder(d = pion[0], h = pion[1] + 0.01);
    difference() {
        socle_bloc();
        // logement du support interchangeable
        translate([logement[0][0], logement[0][1], -support_epaisseur])
            cube([logement[1][0] - logement[0][0], logement[1][1] - logement[0][1], support_epaisseur + 1]);
        batterie_logement();
        reperes_creux();
        // empreinte de la semelle du poteau
        translate([0, 0, z_semelle]) linear_extrude(empreinte_profondeur + 1) offset(r = jeu_semelle) semelle_2d();
        // vis du poteau, têtes dans des lamages par le dessous
        for (p = pied_vis) translate([p[0], p[1], -socle_epaisseur - 1]) {
            cylinder(d = trou_diametre, h = socle_epaisseur + 2);
            cylinder(d = pied_lamage[0], h = pied_lamage[1] + 1);
        }
    }
}

module poteau() {
    difference() {
        montant();
        for (p = pied_vis) translate([p[0], p[1], 0]) {
            // trou borgne, de profondeur fixe : le poteau ne dépend pas de l'épaisseur du socle
            translate([0, 0, z_semelle - 1]) cylinder(d = trou_diametre, h = pied_trou_profondeur);
            // écrou captif, glissé depuis la face latérale la plus proche avant la pose
            translate([0, 0, z_ecrou_pied]) rotate(p[1] > patte_decalage ? 90 : -90)
                ecrou_balaye(ecrou_plats + jeu_ecrou, ecrou_epaisseur + jeu_ecrou);
        }
    }
}

module bras() {
    empreinte_tete();
}

module potence() {
    socle();
    support_v1c();
    poteau();
    bras();
}

// Pyramide de vision : sommet sur l'objectif le plus haut, base = champ au sol.
module champ() {
    hull() {
        translate([0, 0, z_champ]) cube(0.01, center = true);
        translate([-champ_xy[0] / 2, -champ_xy[1] / 2, 0.01]) cube([champ_xy[0], champ_xy[1], 0.01]);
    }
}
