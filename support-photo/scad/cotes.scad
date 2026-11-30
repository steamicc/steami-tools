// Cotation des plans (2D). Valeurs en mm, au centième, avec une virgule.
// Chaque cote écrit `ECHO: "COTE <nom> = <valeur> | <texte>"`, lu par les tests.

cote_texte_taille = 3;
cote_trait = 0.25;
cote_fleche = [2.5, 0.9];      // longueur, demi-largeur
cote_attache = [1, 1.5];       // écart à la pièce, dépassement au-delà de la ligne de cote
police = "Liberation Sans";

function arrondi(v) = round(v * 100) / 100;
function texte_cote(v) = let(s = str(arrondi(v))) chr([for (c = s) c == "." ? ord(",") : ord(c)]);

module trait(a, b, e = cote_trait) {
    hull() {
        translate(a) circle(d = e, $fn = 8);
        translate(b) circle(d = e, $fn = 8);
    }
}

// Flèche pleine, pointe en p, orientée selon le vecteur unitaire u.
module fleche(p, u) {
    n = [-u[1], u[0]];
    polygon([p, p - u * cote_fleche[0] + n * cote_fleche[1], p - u * cote_fleche[0] - n * cote_fleche[1]]);
}

// Texte lisible (jamais à l'envers) le long de la direction u, du côté n du point p.
module texte_le_long(p, u, n, t, taille = cote_texte_taille) {
    angle = atan2(u[1], u[0]);
    retourne = angle > 90 || angle <= -90;
    a = retourne ? angle + 180 : angle;
    haut = [-sin(a), cos(a)];   // « haut » du texte une fois tourné
    translate(p) rotate(a)
        text(t, size = taille, font = police, halign = "center",
             valign = haut * n > 0 ? "bottom" : "top");
}

// Cote linéaire entre a et b (points 2D), ligne de cote décalée de `decalage` (signé, côté gauche de a→b).
module cote(a, b, decalage, nom, prefixe = "") {
    v = b - a;
    longueur = norm(v);
    u = v / longueur;
    s = decalage < 0 ? -1 : 1;
    n = [-u[1], u[0]] * s;
    d = abs(decalage);
    a2 = a + n * d;
    b2 = b + n * d;
    echo(str("COTE ", nom, " = ", arrondi(longueur), " | ", texte_cote(longueur)));
    trait(a + n * cote_attache[0], a2 + n * cote_attache[1]);
    trait(b + n * cote_attache[0], b2 + n * cote_attache[1]);
    trait(a2, b2);
    fleche(a2, -u);
    fleche(b2, u);
    texte_le_long((a2 + b2) / 2 + n * 0.8, u, n, str(prefixe, texte_cote(longueur)));
}

// Cote de diamètre : trait au travers du cercle, selon `angle`, texte au-delà du bord.
module cote_diametre(centre, d, angle, nom) {
    u = [cos(angle), sin(angle)];
    n = [-u[1], u[0]];
    a = centre - u * d / 2;
    b = centre + u * d / 2;
    echo(str("COTE ", nom, " = ", arrondi(d), " | ", texte_cote(d)));
    trait(a, b);
    fleche(a, -u);
    fleche(b, u);
    texte_le_long(centre - u * d / 4 + n * 0.8, u, n, str("Ø ", texte_cote(d)));
}

// Trait de contour (bande d'épaisseur e) d'une forme 2D.
module contour(e = 0.3) {
    difference() {
        offset(delta = e / 2) children();
        offset(delta = -e / 2) children();
    }
}

module titre(p, t, taille = 5) {
    translate(p) text(t, size = taille, font = police, halign = "left", valign = "baseline");
}

// Repère de l'axe optique : croix et mention.
module axe_optique(p = [0, 0], l = 6) {
    trait(p - [l, 0], p + [l, 0]);
    trait(p - [0, l], p + [0, l]);
    translate(p + [1, 1]) text("axe optique", size = 2.2, font = police, halign = "left", valign = "bottom");
}
