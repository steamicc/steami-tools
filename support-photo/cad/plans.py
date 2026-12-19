"""Plans cotés de la potence (cotes d'ajustement pour vérifier un tirage), avec la mise en plan de build123d.

Chaque plan donne des vues en coupe et des cotes calculées à partir des paramètres. Les valeurs des cotes
sont aussi relevées dans un dictionnaire (`Plan.cotes`), versionné à côté du SVG pour les tests.
"""

import math

from build123d import (
    Align,
    Circle,
    Draft,
    ExportSVG,
    ExtensionLine,
    Plane,
    Pos,
    Rot,
    Text,
    Unit,
    section,
)

from cad import jacdac, plateau, poteau, socle, support, tete

POLICE = "Liberation Sans"
STYLE = Draft(font_size=3.0, font=POLICE, decimal_precision=2, display_units=False, unit=Unit.MM,
              arrow_length=2.5, line_width=0.25, extension_gap=1.0, pad_around_text=1.0)


def texte_cote(v):
    """Valeur en mm au centième (arrondi au demi supérieur), avec une virgule, sans zéros inutiles."""
    from decimal import ROUND_HALF_UP, Decimal

    centieme = Decimal(repr(float(v))).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return f"{centieme:.2f}".rstrip("0").rstrip(".").replace(".", ",")


def coupe_xy(piece, z):
    """Coupe horizontale de la pièce à la hauteur z, ramenée dans le plan z = 0."""
    return Pos(0, 0, -z) * section(piece, Plane.XY.offset(z))


def coupe_xz(piece, y):
    """Coupe verticale de la pièce dans le plan y, dessinée dans le plan du dessin avec (x, z) -> (x, y)."""
    plan = Plane(origin=(0, y, 0), x_dir=(1, 0, 0), z_dir=(0, 1, 0))
    return Rot(-90, 0, 0) * Pos(0, -y, 0) * section(piece, plan)


class Plan:
    """Un plan : des contours, des cotes (relevées dans `cotes`) et des titres."""

    def __init__(self):
        self.contours = []
        self.annotations = []
        self.textes = []
        self.cotes = {}

    def contour(self, forme, dx=0, dy=0):
        self.contours.append(Pos(dx, dy, 0) * forme)

    def cote(self, a, b, decalage, nom, dx=0, dy=0):
        """Cote linéaire entre a et b, décalée de `decalage` du côté gauche de a -> b (droite si négatif).

        Le texte se lit toujours de gauche à droite ou de bas en haut. Une cote courte (< 8 mm) a son
        texte reporté au-delà de la ligne de cote, pour ne pas chevaucher les flèches.
        """
        longueur = math.dist(a, b)
        self.cotes[nom] = round(longueur, 2)
        angle = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        if angle > 90 or angle <= -90:  # cote qui va vers la gauche ou vers le bas : on la retourne
            a, b, decalage, angle = b, a, -decalage, angle - 180 if angle > 0 else angle + 180
        bord = [(a[0] + dx, a[1] + dy, 0), (b[0] + dx, b[1] + dy, 0)]
        courte = longueur < 8
        # ExtensionLine décale du côté droit de a -> b pour un offset positif
        self.annotations.append(ExtensionLine(border=bord, offset=-decalage, draft=STYLE,
                                              label=" " if courte else texte_cote(longueur)))
        if courte:
            u = ((b[0] - a[0]) / longueur, (b[1] - a[1]) / longueur)
            gauche = (-u[1], u[0])
            ecart = decalage + (3.5 if decalage >= 0 else -3.5)
            x = (a[0] + b[0]) / 2 + dx + gauche[0] * ecart
            y = (a[1] + b[1]) / 2 + dy + gauche[1] * ecart
            texte = Text(texte_cote(longueur), font_size=STYLE.font_size, font=POLICE)
            self.textes.append(Pos(x, y) * Rot(0, 0, angle) * texte)

    def diametre(self, centre, d, angle, nom, dx=0, dy=0, decalage=None):
        """Cote de diamètre reportée hors du cercle : cote linéaire entre deux points opposés, préfixe « Ø »."""
        self.cotes[nom] = round(d, 2)
        a = math.radians(angle)
        u = (math.cos(a) * d / 2, math.sin(a) * d / 2)
        bord = [(centre[0] - u[0] + dx, centre[1] - u[1] + dy, 0), (centre[0] + u[0] + dx, centre[1] + u[1] + dy, 0)]
        ecart = d / 2 + 6 if decalage is None else decalage
        self.annotations.append(ExtensionLine(border=bord, offset=ecart, draft=STYLE, label=f"Ø {texte_cote(d)}"))

    def titre(self, x, y, texte, taille=5):
        self.textes.append(Pos(x, y) * Text(texte, font_size=taille, font=POLICE, align=(Align.MIN, Align.MIN)))

    def axe_optique(self, x=0, y=0, longueur=6):
        from build123d import Line

        self.annotations.append(Line((x - longueur, y), (x + longueur, y)))
        self.annotations.append(Line((x, y - longueur), (x, y + longueur)))
        self.textes.append(Pos(x + 1, y + 1) * Text("axe optique", font_size=2.2, font=POLICE,
                                                    align=(Align.MIN, Align.MIN)))

    def releve(self):
        """Cotes et empreinte des coupes dessinées (aire et centre de chaque face), pour les tests."""
        faces = []
        for forme in self.contours:
            for face in forme.faces():
                c = face.center()
                faces.append([round(face.area, 1), round(c.X, 2), round(c.Y, 2)])
        return {"cotes": self.cotes, "contours": sorted(faces)}

    def ecrire(self, chemin):
        svg = ExportSVG(unit=Unit.MM, line_weight=0.3)
        svg.add_layer("contours", line_weight=0.3, line_color=(0, 0, 0))
        svg.add_layer("cotes", line_weight=0.2, line_color=(0, 0, 0), fill_color=(0, 0, 0))
        svg.add_layer("textes", line_weight=0.05, line_color=(0, 0, 0), fill_color=(0, 0, 0))
        for forme in self.contours:
            svg.add_shape(forme, layer="contours")
        for forme in self.annotations:
            svg.add_shape(forme, layer="cotes")
        for forme in self.textes:
            svg.add_shape(forme, layer="textes")
        svg.write(str(chemin))


# --- Bras -----------------------------------------------------------------------------------
def plan_bras(p):
    plan = Plan()
    piece = tete.bras(p)
    z_bas = p.z_appui_tete - p.plateau_epaisseur
    demi = p.tete_largeur / 2 + p.jeu_tete
    y_ext = demi + p.bord_epaisseur
    x_bout = -p.objectif_depuis_bout + p.tete_rayon - p.tete_rayon - p.jeu_tete

    # vue de dessus : plateau (ouverture, trous) et coupe juste au-dessus de la face d'appui (bords, plot)
    plan.contour(coupe_xy(piece, z_bas + p.plateau_epaisseur / 2))
    plan.contour(coupe_xy(piece, p.z_appui_tete + 1))
    plan.titre(-30, y_ext + 32, "Bras : vue de dessus (cotes en mm)")
    plan.axe_optique()
    plan.cote((45, -demi), (45, demi), 0.01, "logement_largeur")
    plan.cote((x_bout, 0), (p.x_bord_patte + p.jeu_tete, 0), -(y_ext + 8), "logement_longueur")
    plan.diametre((0, 0), p.ouverture_anneau, 180, "ouverture_anneau")
    plan.cote((0, 0), (p.x_trou, 0), y_ext + 14, "trou_patte_depuis_axe")
    plan.cote((p.x_trou, -p.jonction_entraxe / 2), (p.x_trou, p.jonction_entraxe / 2), -(p.x_dos - p.x_trou + 8),
              "jonction_entraxe")
    plan.cote((p.x_trou - p.reglage_patte - p.trou_diametre / 2, p.patte_decalage),
              (p.x_trou + p.reglage_patte + p.trou_diametre / 2, p.patte_decalage), 4, "trou_patte_longueur")

    # coupe en long dans l'axe de la patte, plateau posé à y = -95
    dy = -95 - z_bas
    plan.contour(coupe_xz(piece, p.patte_decalage), 0, dy)
    plan.titre(-30, -95 + p.bord_hauteur + p.plateau_epaisseur + 22, "Bras : coupe en long, dans l'axe de la patte")
    za = p.z_appui_tete
    plan.cote((40, z_bas), (40, za), 6, "plateau_epaisseur", 0, dy)
    xb = -(p.tete_rayon + p.jeu_tete + p.bord_epaisseur)
    plan.cote((xb, za), (xb, za + p.bord_hauteur), 6, "bord_hauteur", 0, dy)
    plan.cote((p.x_dos, za), (p.x_dos, za + p.plot_hauteur), -8, "plot_hauteur", 0, dy)
    plan.cote((p.x_bord_patte + 6, za + p.tete_epaisseur - p.patte_epaisseur_fenetre - p.jeu_sous_patte),
              (p.x_bord_patte + 6, za), -4, "creux_sous_patte", 0, dy)
    return plan


# --- Socle ----------------------------------------------------------------------------------
def plan_socle(p):
    plan = Plan()
    piece = socle.socle(p)
    x0, x1, y0 = -p.socle_xy[0] / 2, p.x_dos + p.socle_arriere, p.socle_xy[1] / 2
    xe = (p.x_semelle - p.jeu_semelle, p.x_dos + p.jeu_semelle)
    ye = (p.patte_decalage - p.jonction_largeur / 2 - p.jeu_semelle,
          p.patte_decalage + p.jonction_largeur / 2 + p.jeu_semelle)
    ly = p.logement[0][1]

    # vue de dessus : coupe à 0,8 mm sous le dessus (logement, repères, empreinte, poche) et pions
    plan.contour(coupe_xy(piece, -0.8))
    # bord du socle sous le logement et trous des vis du pied : coupe à 1 mm du dessous
    plan.contour(coupe_xy(piece, -p.socle_epaisseur + 1))
    for x, y in p.pions:
        plan.contour(Pos(x, y) * Circle(p.pion[0] / 2))
    plan.titre(x0, y0 + 30, "Socle : vue de dessus (cotes en mm)")
    plan.axe_optique()
    plan.cote((x0, -y0), (x1, -y0), -10, "socle_longueur")
    plan.cote((x1, -y0), (x1, y0), -10, "socle_largeur")
    plan.cote((x0, y0), (p.logement_x_max, y0), 8, "logement_largeur")
    plan.cote((p.logement_x_max, ly), (p.logement_x_max, y0), -(xe[0] - p.logement_x_max) / 2, "logement_longueur")
    plan.cote((0, 0), (0, ly), -6, "axe_bas_logement")
    plan.cote(p.pions[1], p.pions[0], 5, "pions_entraxe")
    plan.diametre(p.pions[0], p.pion[0], 0, "pion", decalage=5)
    plan.diametre((p.reperes_x[0], p.reperes_y), p.boussole + 2 * p.jeu_repere, 0, "boussole_creux", decalage=0.01)
    nx, ny = p.niveau
    e = p.jeu_repere
    plan.cote((p.reperes_x[1] - nx / 2 - e, p.reperes_y - ny / 2 - e),
              (p.reperes_x[1] + nx / 2 + e, p.reperes_y - ny / 2 - e), -4, "niveau_creux")
    plan.cote((xe[0], ye[1]), (xe[1], ye[1]), 8, "empreinte_longueur")
    plan.cote((xe[1], ye[0]), (xe[1], ye[1]), -(x1 - xe[1] + 4), "empreinte_largeur")
    plan.cote((0, 0), (xe[0], 0), 0.01, "axe_empreinte")
    plan.cote(p.pied_vis[0], p.pied_vis[2], -6, "vis_pied_entraxe_x")

    # coupe en y = 0 : logement et empreinte
    dy = -125
    plan.contour(coupe_xz(piece, 0), 0, dy)
    plan.titre(x0, dy + 12, "Socle : coupe en y = 0 (axe optique)")
    plan.cote((x1, -p.socle_epaisseur), (x1, 0), -8, "socle_epaisseur", 0, dy)
    plan.cote((0, -p.support_epaisseur), (0, 0), -4, "logement_profondeur", 0, dy)
    plan.cote((xe[1] - 4, -p.empreinte_profondeur), (xe[1] - 4, 0), -4, "empreinte_profondeur", 0, dy)
    return plan


# --- Support V1c ----------------------------------------------------------------------------
def plan_support(p):
    plan = Plan()
    piece = support.support_v1c(p)
    x0, x1 = -p.socle_xy[0] / 2, p.logement_x_max - p.jeu_support
    y0, y1 = p.logement[0][1] + p.jeu_support, p.socle_xy[1] / 2
    xs = [c[0] for c in p.cuvette_coins]
    ys = [c[1] for c in p.cuvette_coins]
    cx = (min(xs) - p.jeu_carte, max(xs) + p.jeu_carte)
    cy = (min(ys) - p.jeu_carte, max(ys) + p.jeu_carte)

    plan.contour(coupe_xy(piece, -0.8))
    # trou rond et boutonnière, borgnes par le dessous : coupe à 1 mm du dessous
    plan.contour(coupe_xy(piece, -p.support_epaisseur + 1))
    plan.titre(x0, y1 + 30, "Support V1c : vue de dessus (cotes en mm)")
    plan.axe_optique()
    plan.cote((x0, y0), (x1, y0), -10, "support_largeur")
    plan.cote((x1, y0), (x1, y1), -10, "support_longueur")
    plan.cote((cx[0], cy[1]), (cx[1], cy[1]), y1 - cy[1] + 8, "cuvette_largeur")
    plan.cote((cx[0], cy[0]), (cx[0], cy[1]), 4, "cuvette_longueur")

    def rainure_point(origine, angle, q):
        a = math.radians(angle)
        g = (origine[0] + q[0] * math.cos(a) - q[1] * math.sin(a), origine[1] + q[0] * math.sin(a) + q[1] * math.cos(a))
        return p.carte_point(g)

    wp = p.pince[1] / 2 + p.jeu_pince
    plan.cote(rainure_point(p.j8_gerber, p.j8_angle + 90, (14, -wp)),
              rainure_point(p.j8_gerber, p.j8_angle + 90, (14, wp)), -14, "rainure_j8")
    wj = p.jacdac[1] / 2 + p.jeu_jacdac
    bj = -p.carte_bbox[0][0]
    plan.cote(p.carte_point((-(bj + 10), p.jacdac_gerber[1][1] - wj)),
              p.carte_point((-(bj + 10), p.jacdac_gerber[1][1] + wj)), 6, "rainure_jacdac")
    plan.cote(rainure_point((0, 0), p.usb_angle, (-p.usb_largeur / 2, p.usb_rayon_depart + 12)),
              rainure_point((0, 0), p.usb_angle, (p.usb_largeur / 2, p.usb_rayon_depart + 12)), -6, "rainure_usb")
    d = p.pion[0] + 2 * p.jeu_pion
    plan.diametre(p.pions[0], d, 0, "trou_pion", decalage=5)
    (x2, y2) = p.pions[1]
    plan.cote((x2 - p.boutonniere - d / 2, y2), (x2 + p.boutonniere + d / 2, y2), 5, "boutonniere_longueur")

    # coupe en y = 0 : cuvette et creux
    dy = -125
    plan.contour(coupe_xz(piece, 0), 0, dy)
    plan.titre(x0, dy + 12, "Support V1c : coupe en y = 0 (axe optique)")
    plan.cote((x0, -p.support_epaisseur), (x0, 0), 8, "support_epaisseur", 0, dy)
    plan.cote((0, -p.z_creux), (0, 0), -4, "creux", 0, dy)
    plan.cote((cx[0], -p.pcb_epaisseur), (cx[0], 0), 6, "cuvette_profondeur", 0, dy)
    return plan


# --- Poteau ---------------------------------------------------------------------------------
def plan_poteau(p):
    plan = Plan()
    piece = poteau.poteau(p)
    z_haut = p.z_appui_tete - p.plateau_epaisseur
    xs = (p.x_semelle, p.x_dos)
    ys0 = p.patte_decalage - p.jonction_largeur / 2

    # vue de côté : coupe dans une nervure (profil complet), semelle en bas
    dz = -p.z_semelle
    plan.contour(coupe_xz(piece, ys0 + p.nervure[2] / 2), 0, dz)
    plan.titre(xs[0] - 20, z_haut - p.z_semelle + 12, "Poteau : vue de côté (mm)")
    plan.cote((xs[1], p.z_semelle), (xs[1], z_haut), -8, "poteau_hauteur", 0, dz)
    plan.cote((xs[0], p.z_semelle), (xs[0], p.z_semelle + p.semelle_epaisseur), 8, "semelle_epaisseur", 0, dz)

    # semelle coupée à 1 mm du dessous (vis du pied), dessus coupé à 1 mm du haut (vis de jonction)
    dx, dy = 105, -ys0
    plan.contour(coupe_xy(piece, p.z_semelle + 1), dx, dy)
    plan.titre(xs[0] + dx, p.jonction_largeur + 12, "Semelle : coupe à 1 mm du dessous")
    plan.cote((xs[0], ys0), (xs[1], ys0), -8, "semelle_longueur", dx, dy)
    plan.cote((xs[1], ys0), (xs[1], ys0 + p.jonction_largeur), -8, "semelle_largeur", dx, dy)
    plan.cote(p.pied_vis[0], p.pied_vis[1], 6, "vis_pied_entraxe_y", dx, dy)
    dy2 = dy + 75
    plan.contour(coupe_xy(piece, z_haut - 1), dx, dy2)
    plan.titre(xs[0] + dx, 75 + p.jonction_largeur + 12, "Dessus du poteau : coupe à 1 mm du haut")
    plan.cote((p.x_trou, p.patte_decalage - p.jonction_entraxe / 2), (p.x_trou, p.patte_decalage + p.jonction_entraxe / 2),
              -(p.x_dos - p.x_trou + 6), "jonction_entraxe", dx, dy2)
    plan.cote((p.x_montant, ys0 + p.jonction_largeur), (p.x_trou, ys0 + p.jonction_largeur), 5,
              "jonction_depuis_avant", dx, dy2)
    return plan


# --- Plateaux de rangement ------------------------------------------------------------------
def demi_largeur_carte(p, y):
    """Abscisse du bord +X de la carte à l'ordonnée y (repère de la potence)."""
    points = [p.carte_point(q) for q in p.carte_contour]
    xs = [a[0] + (y - a[1]) / (b[1] - a[1]) * (b[0] - a[0])
          for a, b in zip(points, points[1:] + points[:1]) if (a[1] - y) * (b[1] - y) < 0]
    return max(xs)


def plan_plateau_carte(p):
    plan = Plan()
    piece = plateau.plateau_carte(p)
    (x0, y0), (x1, y1) = plateau.gabarit(p)
    e = p.support_epaisseur

    plan.contour(coupe_xy(piece, -0.8))
    # trous des pions, borgnes par le dessous : coupe à 1 mm du dessous ; pions de pile sur le dessus
    plan.contour(coupe_xy(piece, -e + 1))
    plan.titre(x0, y1 + 30, "Plateau de carte V1c : vue de dessus (cotes en mm)")
    plan.axe_optique()
    plan.cote((x0, y0), (x1, y0), -10, "plateau_largeur")
    plan.cote((x1, y0), (x1, y1), -18, "plateau_longueur")
    (a, b) = p.pions_pile
    plan.cote((a[0] - p.pion[0] / 2, a[1]), (a[0] + p.pion[0] / 2, a[1]), -4, "pion_pile")
    plan.cote((b[0], a[1]), a, y1 - a[1] + 8, "pions_pile_x")
    plan.cote((x0, b[1]), (x0, a[1]), 8, "pions_pile_y")
    longueur = p.jacdac[0] - p.jacdac_recouvrement + p.jeu_traverse
    bord = p.carte_point(p.carte_bbox[0])[0] - longueur
    yj = p.carte_point(p.jacdac_gerber[1])[1]
    wj = p.jacdac[1] / 2 + p.jeu_jacdac
    plan.cote((x0, yj - wj), (bord, yj - wj), -6, "traverse")
    plan.cote((bord + 6, yj - wj), (bord + 6, yj + wj), 4, "logement_jacdac")
    plan.cote((x0 + 6, yj - p.passage_cable / 2), (x0 + 6, yj + p.passage_cable / 2), -4, "passage_cable")

    # coupe dans le bout arrondi, à l'écart de Jacdac : rebord et paliers
    y, dy = 28, -115
    plan.contour(coupe_xz(piece, y), 0, dy)
    plan.titre(x0, dy + 14, f"Plateau de carte V1c : coupe en y = {y}")
    plan.cote((x0, -e), (x0, 0), 8, "plateau_epaisseur", 0, dy)
    xb = demi_largeur_carte(p, y) - 1
    plan.cote((xb, -p.pcb_epaisseur - p.plateau_rebord_epaisseur), (xb, -p.pcb_epaisseur), 8, "rebord_epaisseur", 0, dy)
    return plan


def plan_plateau_jacdac(p):
    plan = Plan()
    piece = jacdac.plateau_jacdac(p)
    (x0, y0), (x1, y1) = plateau.gabarit(p)
    e, t = p.support_epaisseur, p.table_epaisseur

    plan.contour(coupe_xy(piece, -t / 2))
    plan.titre(x0, y1 + 30, "Plateau Jacdac : table, vue de dessus (cotes en mm)")
    plan.cote((x0, y0), (x1, y0), -10, "plateau_largeur")
    plan.cote((x1, y0), (x1, y1), -10, "plateau_longueur")
    (c, r) = p.grille
    coin, haut = jacdac.trou(p, 0, 0), jacdac.trou(p, c - 1, r - 1)
    plan.cote((coin[0], haut[1]), haut, y1 - haut[1] + 8, "grille_largeur")
    plan.cote(coin, (coin[0], haut[1]), coin[0] - x0 + 8, "grille_longueur")
    plan.cote(jacdac.trou(p, 4, 5), jacdac.trou(p, 5, 5), 5, "grille_pas")
    (x, y), d = jacdac.trou(p, 7, 7), p.picot_tige[0] + 2 * p.jeu_tige
    plan.cote((x - d / 2, y), (x + d / 2, y), -2.5, "trou_tige")

    # jupe, bossages et trous des pions : coupe à 2 mm du dessous
    dx = x1 - x0 + 45
    plan.contour(coupe_xy(piece, -e + 2), dx)
    plan.titre(x0 + dx, y1 + 30, "Jupe et bossages : coupe à 2 mm du dessous")
    plan.cote((x0, y0 + 50), (x0 + p.jupe, y0 + 50), 4, "jupe", dx)

    # coupe dans une rangée de trous
    y, dy = jacdac.trou(p, 0, 3)[1], -115
    plan.contour(coupe_xz(piece, y), 0, dy)
    plan.titre(x0, dy + 14, "Plateau Jacdac : coupe dans une rangée de trous")
    plan.cote((x0, -e), (x0, 0), 8, "hauteur", 0, dy)
    plan.cote((x1, -t), (x1, 0), -8, "table_epaisseur", 0, dy)
    return plan


PLANS = {"bras": plan_bras, "socle": plan_socle, "support": plan_support, "poteau": plan_poteau,
         "plateau-carte": plan_plateau_carte, "plateau-jacdac": plan_plateau_jacdac}
