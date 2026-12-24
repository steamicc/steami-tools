"""Paramètres de la potence photo STeaMi (mm), Sources : ../releves.md.

Repère : origine sur l'axe optique au niveau du dessus du circuit de la carte ; +X de l'objectif vers
la patte de la tête (vers le montant) ; +Z en haut.

Les valeurs de base sont des champs de la dataclass `Params` ; les grandeurs dérivées sont des
propriétés, recalculées pour chaque variante (`dataclasses.replace(PARAMS, vis_longueur=10)`).
"""

import math
from dataclasses import dataclass
from functools import cached_property

from cad import contour


@dataclass(frozen=True)
class Params:
    # --- Hauteur ---------------------------------------------------------------------------
    objectif_carte: float = 116  # face vitrée de l'objectif -> dessus du circuit, avec la cale nominale
    # (objectif à 120 mm de la table, V1c posée : circuit à ~4 mm = 10 - 6 du support d'écran)
    marge_cale: float = 3  # la potence est dessinée plus basse d'autant ; la cale nominale la compense
    cale_epaisseur: float = 0  # cale glissée sous la tête (0 à 5 mm) : sert au calcul de la vis

    # --- Tête de la caméra (pied à coulisse, 2026-11-30) ------------------------------------
    tete_longueur: float = 100.06
    tete_largeur: float = 49.76
    tete_epaisseur: float = 17.08  # corps seul, sans l'anneau
    anneau_diametre: float = 47.74
    anneau_saillie: float = 23.87 - 17.08  # l'anneau dépasse sous la face du corps (corps + anneau - corps)

    # --- Patte de fixation (pied à coulisse, 2026-11-30) -----------------------------------
    patte_largeur: float = 16.39
    patte_longueur: float = 40.76  # depuis le corps
    patte_epaisseur: float = 7.48  # partie percée, affleure la face des boutons
    patte_decalage: float = 0  # choix : patte centrée sur le corps (photo du dessous)
    patte_lamage: float = 4.5  # profondeur du lamage (Ø 8,8) : la vis ne serre que le reste de la patte
    trou_diametre: float = 5.5
    cable_passage: float = 12  # largeur du passage du câble dans le pont du plateau
    fenetre_patte: float = 20.18  # partie épaisse de la patte (fenêtre du câble), depuis le corps
    patte_epaisseur_fenetre: float = 16.84  # épaisseur de cette partie : elle passe à 0,24 mm du plateau sans cale
    jeu_sous_patte: float = 1  # plateau creusé sous cette partie
    reglage_patte: float = 1.5  # trou de patte oblong : ±1,5 mm selon X
    jeu_fenetre: float = 1.5  # jeu entre la partie épaisse de la patte et le plot

    # --- Empreinte -------------------------------------------------------------------------
    jeu_tete: float = 0.5
    plateau_epaisseur: float = 5
    bord_hauteur: float = 9  # reste >= 4 mm de bord avec la cale de 5 mm
    bord_epaisseur: float = 2.4

    # --- Visserie M5 -----------------------------------------------------------------------
    ecrou_plats: float = 8
    ecrou_epaisseur: float = 4
    jeu_ecrou: float = 0.3
    ecrou_profondeur: float = 3  # matière entre le dessus du plot et l'écrou
    vis_longueur: float = 25  # sous tête : M5 × 25 (patte avec la cale de 5 mm, et jonction)
    jonction_entraxe: float = 30  # 2 vis M5 bras -> montant, de part et d'autre de la patte
    jonction_largeur: float = 44  # largeur du plot et du dessus du montant (Y)

    # --- Relevés de la tâche 1 -------------------------------------------------------------
    capteur_rotation: float = 90  # 90 : le grand côté de l'image suit Y
    usb_angle: float = 16  # degrés, depuis +Y du Gerber vers -X du Gerber
    usb_largeur: float = 14
    batterie: tuple = (40, 20, 10)

    # --- Carte et socle --------------------------------------------------------------------
    pcb_epaisseur: float = 1.6
    carte_dessous: float = 8.4  # sous la carte : buzzer 3 mm (V1c), connecteurs Grove (V1b)
    jeu_carte: float = 0.3
    rebord: float = 2.5  # largeur d'appui du circuit
    fond_epaisseur: float = 3
    socle_epaisseur: float = 16  # fond_epaisseur sous le support interchangeable
    support_epaisseur: float = 13  # support de carte : creux de 11 mm + 2 mm de fond
    jeu_support: float = 0.2  # entre le support et les parois du logement
    logement_x_max: float = 44  # paroi du logement côté poteau ; ouvert côtés -X et +Y
    pion: tuple = (4, 3)  # pions de placement : diamètre, hauteur (imprimés avec le socle)
    jeu_pion: float = 0.1  # trou Ø 4,2 : support placé au dixième
    boutonniere: float = 2  # la boutonnière du pion 2 laisse ±2 mm selon X
    boussole: float = 20  # repère : boussole bouton Ø 20 (cote nominale, à mesurer à réception)
    niveau: tuple = (32, 7)  # repère : niveau à bulle 32 × 7, couché selon X (cote nominale)
    reperes_hauteur: tuple = (8, 7)  # estimation : hauteur de la boussole et du niveau (à mesurer à réception)
    reperes_profondeur_choisie: tuple | None = None  # profondeur des creux, si elle diffère de reperes_hauteur
    reperes_x: tuple = (41, -25)  # centres de la boussole et du niveau, dans la bande du bas du champ
    jeu_repere: float = 0.15
    magnetometre_gerber: tuple = (2.5, 0)  # U9 (pick and place de la V1c) : aucune vis à moins de magnetometre_distance
    magnetometre_distance: float = 60
    reperes_cadrage: float = 116  # objectif -> circuit pour placer les repères (cadrage nominal, cale de 3 mm)
    socle_min: tuple = (158, 120)  # [grand côté, petit côté] : couvre le champ jusqu'à objectif_carte = 126
    decalage_carte: tuple = (0, 0)  # [x, y] : décaler la carte sous l'objectif
    doigt_rayon: float = 9  # encoches pour saisir la carte
    doigt_gerber: tuple = (24.1, -40)  # bord de la carte (repère Gerber), symétrique en X
    usb_profondeur: float = 7.5  # fiche USB-C branchée sous le circuit
    usb_rayon_depart: float = 26  # depuis le centre du bout arrondi (repère Gerber)
    grove_gerber: tuple = ((14, -21), (34, -3))  # V1b : connecteurs Grove sous la carte, [|x| min, y min], [|x| max, y max]
    batterie_position: tuple = (58, -52)  # coin de la poche (x, y), hors champ, du côté du connecteur micro:bit
    tunnel: tuple = (8, 6)  # largeur, hauteur du tunnel du fil de batterie
    nervure: tuple = (30, 40, 5)  # longueur, hauteur, épaisseur des renforts du montant
    jonction_lamage: tuple = (10, 10)  # diamètre, profondeur du lamage des vis de jonction
    jonction_ecrou_profondeur: float = 4  # matière entre le dessus du montant et l'écrou
    semelle_epaisseur: float = 8  # semelle du poteau, emboîtée dans le socle
    empreinte_profondeur: float = 5  # empreinte de la semelle dans le dessus du socle
    jeu_semelle: float = 0.2
    semelle_rayon: float = 1  # arêtes verticales de la semelle (coins de l'empreinte)
    socle_arriere: float = 4  # socle prolongé derrière le poteau pour fermer l'empreinte
    vis_pied_longueur: float = 25  # M5 × 25 par le dessous du socle, comme les autres vis
    pied_lamage: tuple = (10, 6)  # diamètre, profondeur des lamages sous le socle (tête de 5 mm + affaissement du pont)
    pied_vis_ecart: float = 10  # vis à ±10 mm de l'axe de la patte (Y)
    pied_vis_recul: tuple = (5.5, 6.5)  # rangées de vis : depuis la face avant, depuis la face arrière du montant
    pied_trou_profondeur: float = 24  # trou borgne des vis du pied, depuis 1 mm sous la semelle (poteau du premier tirage)
    ecrou_pied_hauteur: float = 3  # matière sous l'écrou, dans la semelle
    semelle_chanfrein: float = 0.5  # chanfrein du dessous de la semelle (pied d'éléphant)

    # --- Pince SWD sur J8 (pied à coulisse, 2026-11-30) ------------------------------------
    j8_gerber: tuple = (-22.57, -34.47)  # centre de J8 (pick and place de la V1c, repère Gerber)
    j8_angle: float = 84  # rotation de J8 : la rangée de pastilles longe le bord de la carte
    pince: tuple = (60.63, 16.22, 21.19)  # pince pogo fermée : longueur, largeur, épaisseur fermée sur la carte
    pince_machoire: float = 5.24  # mâchoire du bas, sous le circuit
    pince_bout: float = 3  # estimation : bout des mâchoires au-delà de J8, vers l'intérieur de la carte
    jeu_pince: float = 1

    # --- Jacdac (pied à coulisse, 2026-11-30) ----------------------------------------------
    jacdac_gerber: tuple = ((26.233, 0), (-26.2325, 0))  # J6, J5 (pick and place de la V1c, repère Gerber)
    jacdac: tuple = (14.15, 9.53, 5.03)  # connecteur : longueur jusqu'au câble, largeur, épaisseur
    jacdac_manchon: float = 18.5  # longueur du connecteur avec son manchon (plan jacdac-ddk, 2020-11-28)
    jacdac_cable: tuple = (4.5, 1.5)  # câble plat : largeur, épaisseur (même plan)
    jacdac_recouvrement: float = 4  # estimation : longueur du connecteur engagée sur la carte
    jeu_jacdac: float = 1

    # --- Plateaux de rangement (2026-12-19) --------------------------------------------------
    carte_dessus: float = 6  # écran (utilisateur, 2026-11-27) ; le D-PAD atteint 5 mm (STEP de la V1c)
    carte_sous: float = 3.73  # connecteur de batterie J1, sous le circuit (STEP de la V1c)
    j3_j4: tuple = ((22.78, -11.88), (6, 4.25), 2.96, 60)  # centre (symétrique en X), corps, hauteur, angle (STEP)
    jeu_j3_j4: float = 1  # autour de J3 et J4, pris sur le rebord
    carte_bord_nu: float = -54  # sous ce y (Gerber), aucun composant : connecteur micro:bit (pick and place)
    plateau_rebord_epaisseur: float = 2.5  # rebord d'appui du circuit, ouvert par le dessous
    plateau_usb_profondeur: float = 8.5  # rainure USB-C : la fiche peut partir de z = -1,6
    plateau_usb_degagement: float = 1  # sous le plateau, au-dessus de la fiche de la carte du dessous
    pions_pile: tuple = ((39, 70), (-55, -33))  # dans un trou rond, puis dans une boutonnière selon X
    boutonniere_pile: float = 1  # ±1 mm selon X ; diamètre, hauteur et jeu : ceux des pions du banc
    jeu_traverse: float = 1  # entre le bout du manchon, connecteur sorti de la carte, et la traverse
    encoche_cable: tuple = (3, 1)  # profondeur dessus, dessous : il reste 9 mm de traverse
    passage_cable: float = 5.5  # largeur des encoches : celle du câble, et 0,5 mm de jeu par côté
    etiquette: tuple = (30, 9, 0.4)  # creux pour l'étiquette, face +Y : largeur, hauteur, profondeur
    etiquette_x: float = 20  # centre, à l'écart de la rainure USB-C

    # --- Plateau Jacdac (format EC30 : github.com/jacdac/jacdac-docs, ddk/design/ec30) -------
    grille: tuple = (10, 12)  # trous : colonnes, rangées
    grille_pas: float = 10  # pas des trous de fixation EC30
    grille_origine: tuple = (-53, -39.5)  # premier trou
    table_epaisseur: float = 4
    jupe: float = 3  # épaisseur de la jupe
    jupe_moins_y: float = 1.8  # côté -Y : la jupe passe à côté de la carte du dessous
    jupe_passage: float = 6  # hauteur libre devant J5, au-dessus du circuit du dessous
    jupe_prise: float = 30  # longueur des ouvertures pour les doigts, sous la table, côtés ±X
    jupe_prise_y: tuple = (50, 45)  # leurs centres : côté -X, côté +X
    bossage_rayon: float = 4.6  # autour des trous des pions, sous la table
    bossage_retrait: float = 1  # entre le bossage du pion 1 et le circuit du dessous
    picot_tige: tuple = (4, 3.8)  # diamètre, longueur : ne dépasse pas sous la table
    jeu_tige: float = 0.1  # par côté : trou 3 de l'éprouvette, le picot entre et sort sans forcer (2026-12-22)
    serrage_tige: float = 0.1  # par côté : la tige fendue, au repos, dépasse le trou ; ses moitiés se referment (2026-12-24)
    picot_fente: tuple = (0.8, 3)  # largeur, entame au-dessus de la tige : les moitiés font ressort
    picot_meplat: float = 1.3  # de l'axe au méplat d'impression : le téton (Ø 2,9) touche encore le plateau
    chanfrein_tige: float = 0.4  # bout des tiges et entrée des trous : pied d'éléphant de la première couche
    picot_collerette: tuple = (5, 6)  # diamètre, hauteur : le connecteur branché passe sous le module
    picot_teton: tuple = (2.9, 3)  # diamètre, hauteur, pour le trou EC30 de 3,1 mm
    potelet: tuple = (6, 25, 9)  # diamètre, hauteur, diamètre de la tête
    module_bord: tuple = (2.5, 1.5)  # EC30 : du trou au bord, puis dépassement du connecteur

    # --- Champ de la caméra ----------------------------------------------------------------
    champ_ref: tuple = (140.6, 105.4)  # mesuré à champ_ref_distance de l'objectif
    champ_ref_distance: float = 119
    cale_max: float = 5
    marge_champ: float = 3

    # --- Grandeurs dérivées : tête et patte ------------------------------------------------
    @property
    def tete_rayon(self):  # bout arrondi, opposé à la patte
        return self.tete_largeur / 2

    @property
    def objectif_depuis_bout(self):  # choix : anneau concentrique au bout arrondi (photo du dessous)
        return self.tete_rayon

    @property
    def ouverture_anneau(self):
        return self.anneau_diametre + 3

    @property
    def trou_depuis_bout(self):  # bord du trou à 5,02 du bout libre ; Ø du trou de patte non mesuré
        return 5.02 + self.trou_diametre / 2

    @property
    def z_objectif(self):  # sans cale
        return self.objectif_carte - self.marge_cale

    @property
    def z_appui_tete(self):  # face du corps côté objectif
        return self.z_objectif + self.anneau_saillie

    @property
    def x_bord_patte(self):  # bord du corps côté patte
        return self.tete_longueur - self.objectif_depuis_bout

    @property
    def x_trou(self):
        return self.x_bord_patte + self.patte_longueur - self.trou_depuis_bout

    @property
    def x_bout_patte(self):
        return self.x_bord_patte + self.patte_longueur

    @property
    def plot_hauteur(self):  # sous la patte, depuis la face d'appui
        return self.tete_epaisseur - self.patte_epaisseur

    # --- Grandeurs dérivées : champ, socle, poteau -----------------------------------------
    @property
    def z_creux(self):
        return self.pcb_epaisseur + self.carte_dessous + 1

    @property
    def z_champ(self):  # objectif le plus haut
        return self.z_objectif + self.cale_max

    @property
    def champ_sol(self):
        return tuple(c * self.z_champ / self.champ_ref_distance + 2 * self.marge_champ for c in self.champ_ref)

    @property
    def champ_xy(self):
        return (self.champ_sol[1], self.champ_sol[0]) if self.capteur_rotation == 90 else self.champ_sol

    @property
    def socle_xy(self):
        return (self.socle_min[1], self.socle_min[0]) if self.capteur_rotation == 90 else self.socle_min

    @property
    def x_montant(self):  # face avant du montant et début du plot
        return self.x_bord_patte + self.fenetre_patte + self.jeu_fenetre

    @property
    def x_dos(self):  # face arrière du montant
        return self.x_bout_patte + self.bord_epaisseur

    @property
    def x_semelle(self):  # avant de la semelle, devant les nervures
        return self.x_montant - self.nervure[0] - 3

    @property
    def z_semelle(self):  # dessous de la semelle = fond de l'empreinte
        return -self.empreinte_profondeur

    @property
    def z_ecrou_pied(self):
        return self.z_semelle + self.ecrou_pied_hauteur

    @property
    def z_tete_vis_pied(self):  # appui des têtes de vis, au fond des lamages
        return -self.socle_epaisseur + self.pied_lamage[1]

    @property
    def pied_vis(self):
        return tuple(
            (x, self.patte_decalage + sy * self.pied_vis_ecart)
            for x in (self.x_montant + self.pied_vis_recul[0], self.x_dos - self.pied_vis_recul[1])
            for sy in (-1, 1)
        )

    @property
    def z_plot(self):
        return self.z_appui_tete + self.plot_hauteur

    @property
    def z_ecrou_patte(self):
        return self.z_plot - self.ecrou_profondeur - self.ecrou_epaisseur - self.jeu_ecrou

    @property
    def z_ecrou_jonction(self):
        return (
            self.z_appui_tete
            - self.plateau_epaisseur
            - self.jonction_ecrou_profondeur
            - self.ecrou_epaisseur
            - self.jeu_ecrou
        )

    # --- Grandeurs dérivées : carte --------------------------------------
    @property
    def carte_bbox(self):
        return contour.lire()[0]

    @property
    def carte_contour(self):
        return contour.lire()[1]

    @property
    def carte_rotation(self):
        # capteur_rotation = 90 : carte non tournée, J8 (SWD) du côté opposé au montant
        return 0 if self.capteur_rotation == 90 else 90

    @property
    def carte_centre(self):
        (x0, y0), (x1, y1) = self.carte_bbox
        return ((x0 + x1) / 2, (y0 + y1) / 2)

    def carte_point(self, p):
        """Point du repère du Gerber exprimé dans le repère de la potence."""
        qx, qy = p[0] - self.carte_centre[0], p[1] - self.carte_centre[1]
        a = math.radians(self.carte_rotation)
        return (
            self.decalage_carte[0] + qx * math.cos(a) - qy * math.sin(a),
            self.decalage_carte[1] + qx * math.sin(a) + qy * math.cos(a),
        )

    # --- Grandeurs dérivées : support interchangeable ------------
    @cached_property
    def cuvette_coins(self):
        (x0, y0), (x1, y1) = self.carte_bbox
        return tuple(self.carte_point(c) for c in ((x0, y0), (x1, y1), (x0, y1), (x1, y0)))

    @property
    def cuvette_y_min(self):
        return min(c[1] for c in self.cuvette_coins) - self.jeu_carte

    @property
    def logement(self):
        # ouvert côtés -X et +Y, bas à 2 mm sous la cuvette de la V1c
        return (
            (-self.socle_xy[0] / 2 - 1, self.cuvette_y_min - 2),
            (self.logement_x_max, self.socle_xy[1] / 2 + 1),
        )

    @property
    def pions(self):  # pion 1 : trou rond ; pion 2 : boutonnière
        return tuple((x, self.logement[0][1] + 2.5) for x in (5, -50))

    @property
    def reperes_profondeur(self):
        # creux aussi profonds que les objets : les repères affleurent, l'image est jugée à z = 0
        return self.reperes_hauteur if self.reperes_profondeur_choisie is None else self.reperes_profondeur_choisie

    @property
    def image_reelle(self):
        # image réelle à la hauteur nominale (reperes_cadrage), sans marge
        sol = tuple(c * self.reperes_cadrage / self.champ_ref_distance for c in self.champ_ref)
        return (sol[1], sol[0]) if self.capteur_rotation == 90 else sol

    @property
    def reperes_y(self):  # milieu de la bande du bas
        return (self.logement[0][1] - self.image_reelle[1] / 2) / 2


PARAMS = Params()
