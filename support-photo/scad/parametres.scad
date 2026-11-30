// Paramètres de la potence photo STeaMi (mm). Sources : ../releves.md
// Repère : origine sur l'axe optique au niveau du dessus du circuit de la
// carte ; +X de l'objectif vers la patte de la tête (vers le montant) ; +Z en haut.

$fn = 96;

// --- Hauteur -------------------------------------------------------------
objectif_carte = 116;   // face vitrée de l'objectif -> dessus du circuit, avec la cale nominale
                        // (objectif à 120 mm de la table, V1c posée : circuit à ~4 mm = 10 - 6 du support d'écran)
marge_cale = 3;         // la potence est dessinée plus basse d'autant ; la cale nominale la compense
cale_epaisseur = 0;     // cale glissée sous la tête (0 à 5 mm) : sert au calcul de la vis

// --- Tête de la caméra (pied à coulisse, 2026-11-30) ----------------------
tete_longueur = 100.06;
tete_largeur = 49.76;
tete_epaisseur = 17.08;         // corps seul, sans l'anneau
tete_rayon = tete_largeur / 2;  // bout arrondi, opposé à la patte
objectif_depuis_bout = tete_rayon; // choix : anneau concentrique au bout arrondi (photo du dessous)
anneau_diametre = 47.74;
anneau_saillie = 23.87 - 17.08; // l'anneau dépasse sous la face du corps (corps + anneau - corps)
ouverture_anneau = anneau_diametre + 3;

// --- Patte de fixation (pied à coulisse, 2026-11-30) ---------------------
patte_largeur = 16.39;
patte_longueur = 40.76;         // depuis le corps
patte_epaisseur = 7.48;         // partie percée, affleure la face des boutons
patte_decalage = 0;             // choix : patte centrée sur le corps (photo du dessous)
patte_lamage = 4.5;             // profondeur du lamage (Ø 8,8) : la vis ne serre que le reste de la patte
trou_diametre = 5.5;
trou_depuis_bout = 5.02 + trou_diametre / 2; // bord du trou à 5,02 du bout libre ; Ø du trou de patte non mesuré
cable_passage = 12;             // largeur du passage du câble dans le pont du plateau
fenetre_patte = 20.18;          // partie épaisse de la patte (fenêtre du câble), depuis le corps
patte_epaisseur_fenetre = 16.84; // épaisseur de cette partie : elle passe à 0,24 mm du plateau sans cale
jeu_sous_patte = 1;             // plateau creusé sous cette partie
reglage_patte = 1.5;            // trou de patte oblong : ±1,5 mm selon X
jeu_fenetre = 1.5;              // jeu entre la partie épaisse de la patte et le plot

// --- Empreinte -----------------------------------------------------------
jeu_tete = 0.5;
plateau_epaisseur = 5;
bord_hauteur = 9;               // reste >= 4 mm de bord avec la cale de 5 mm
bord_epaisseur = 2.4;

// --- Visserie M5 ---------------------------------------------------------
ecrou_plats = 8;
ecrou_epaisseur = 4;
jeu_ecrou = 0.3;
ecrou_profondeur = 3;           // matière entre le dessus du plot et l'écrou
vis_longueur = 25;              // sous tête : M5 × 25 (patte avec la cale de 5 mm, et jonction)
jonction_entraxe = 30;          // 2 vis M5 bras -> montant, de part et d'autre de la patte
jonction_largeur = 44;          // largeur du plot et du dessus du montant (Y)

// --- Relevés de la tâche 1 ----------------------------------------------
capteur_rotation = 90;          // 90 : le grand côté de l'image suit Y
usb_angle = 16;                 // degrés, depuis +Y du Gerber vers -X du Gerber
usb_largeur = 14;
batterie = [40, 20, 10];

// --- Grandeurs dérivées --------------------------------------------------
z_objectif = objectif_carte - marge_cale;              // sans cale
z_appui_tete = z_objectif + anneau_saillie;             // face du corps côté objectif
x_bord_patte = tete_longueur - objectif_depuis_bout;    // bord du corps côté patte
x_trou = x_bord_patte + patte_longueur - trou_depuis_bout;
x_bout_patte = x_bord_patte + patte_longueur;
plot_hauteur = tete_epaisseur - patte_epaisseur;        // sous la patte, depuis la face d'appui

// --- Carte et socle (tâche 4) -------------------------------------------
pcb_epaisseur = 1.6;
carte_dessous = 8.4;            // sous la carte : buzzer 3 mm (V1c), connecteurs Grove (V1b)
jeu_carte = 0.3;
rebord = 2.5;                   // largeur d'appui du circuit
fond_epaisseur = 3;
socle_epaisseur = 16;           // fond_epaisseur sous le support interchangeable
support_epaisseur = 13;         // support de carte : creux de 11 mm + 2 mm de fond
jeu_support = 0.2;              // entre le support et les parois du logement
logement_x_max = 44;            // paroi du logement côté poteau ; ouvert côtés -X et +Y
pion = [4, 3];                  // pions de placement : diamètre, hauteur (imprimés avec le socle)
jeu_pion = 0.1;                 // trou Ø 4,2 : support placé au dixième
boutonniere = 2;                // la boutonnière du pion 2 laisse ±2 mm selon X
boussole = 20;                  // repère : boussole bouton Ø 20 (cote nominale, à mesurer à réception)
niveau = [32, 7];               // repère : niveau à bulle 32 × 7, couché selon X (cote nominale)
reperes_hauteur = [8, 7];       // estimation : hauteur de la boussole et du niveau (à mesurer à réception)
reperes_profondeur = reperes_hauteur; // creux aussi profonds : les repères affleurent, l'image est jugée à z = 0
reperes_x = [41, -25];          // centres de la boussole et du niveau, dans la bande du bas du champ
jeu_repere = 0.15;
magnetometre_gerber = [2.5, 0];  // U9 (pick and place de la V1c) : aucune vis à moins de magnetometre_distance
magnetometre_distance = 60;
reperes_cadrage = 116;          // objectif -> circuit pour placer les repères (cadrage nominal, cale de 3 mm)
socle_min = [158, 120];         // [grand côté, petit côté] : couvre le champ jusqu'à objectif_carte = 126 (poteau réimprimé plus haut)
decalage_carte = [0, 0];        // [x, y] : décaler la carte sous l'objectif
doigt_rayon = 9;                // encoches pour saisir la carte
doigt_gerber = [24.1, -40];     // bord de la carte (repère Gerber), symétrique en X
usb_profondeur = 7.5;            // fiche USB-C branchée sous le circuit
usb_rayon_depart = 26;          // depuis le centre du bout arrondi (repère Gerber)
grove_gerber = [[14, -21], [34, -3]]; // V1b : connecteurs Grove sous la carte, [|x| min, y min], [|x| max, y max] (repère Gerber)
batterie_position = [58, -52];  // coin de la poche (x, y), hors champ, du côté du connecteur micro:bit (sortie du fil)
tunnel = [8, 6];                // largeur, hauteur du tunnel du fil de batterie
nervure = [30, 40, 5];          // longueur, hauteur, épaisseur des renforts du montant
jonction_lamage = [10, 10];     // diamètre, profondeur du lamage des vis de jonction
jonction_ecrou_profondeur = 4;  // matière entre le dessus du montant et l'écrou
semelle_epaisseur = 8;          // semelle du poteau, emboîtée dans le socle
empreinte_profondeur = 5;       // empreinte de la semelle dans le dessus du socle
jeu_semelle = 0.2;
semelle_rayon = 1;              // arêtes verticales de la semelle (coins de l'empreinte)
socle_arriere = 4;              // socle prolongé derrière le poteau pour fermer l'empreinte
decalage_controle = [0, 0];     // contrôle du jeu de la semelle (tests)
vis_pied_longueur = 25;         // M5 × 25 par le dessous du socle, comme les autres vis
pied_lamage = [10, 6];          // diamètre, profondeur des lamages sous le socle (tête de 5 mm + affaissement du pont)
pied_vis_ecart = 10;            // vis à ±10 mm de l'axe de la patte (Y)
pied_vis_recul = [5.5, 6.5];    // rangées de vis : depuis la face avant, depuis la face arrière du montant
pied_trou_profondeur = 24;      // trou borgne des vis du pied, depuis 1 mm sous la semelle (poteau du premier tirage)
ecrou_pied_hauteur = 3;         // matière sous l'écrou, dans la semelle
semelle_chanfrein = 0.5;        // chanfrein du dessous de la semelle (pied d'éléphant)

// --- Pince SWD sur J8 (pied à coulisse, 2026-11-30) ----------------------
j8_gerber = [-22.57, -34.47];   // centre de J8 (pick and place de la V1c, repère Gerber)
j8_angle = 84;                  // rotation de J8 : la rangée de pastilles longe le bord de la carte
pince = [60.63, 16.22, 21.19];  // pince pogo fermée : longueur, largeur, épaisseur fermée sur la carte
pince_machoire = 5.24;          // mâchoire du bas, sous le circuit
pince_bout = 3;                 // estimation : bout des mâchoires au-delà de J8, vers l'intérieur de la carte
jeu_pince = 1;

// --- Jacdac (pied à coulisse, 2026-11-30) --------------------------------
jacdac_gerber = [[26.233, 0], [-26.2325, 0]]; // J6, J5 (pick and place de la V1c, repère Gerber)
jacdac = [14.15, 9.53, 5.03];   // connecteur : longueur jusqu'au câble, largeur, épaisseur
jacdac_recouvrement = 4;        // estimation : longueur du connecteur engagée sur la carte
jeu_jacdac = 1;

// --- Champ de la caméra -------------------------------------------------
champ_ref = [140.6, 105.4];     // mesuré à champ_ref_distance de l'objectif
champ_ref_distance = 119;
cale_max = 5;
marge_champ = 3;

z_creux = pcb_epaisseur + carte_dessous + 1;
z_champ = z_objectif + cale_max;                         // objectif le plus haut
champ_sol = champ_ref * z_champ / champ_ref_distance + [2, 2] * marge_champ;
champ_xy = capteur_rotation == 90 ? [champ_sol[1], champ_sol[0]] : champ_sol;
socle_xy = capteur_rotation == 90 ? [socle_min[1], socle_min[0]] : socle_min;
x_montant = x_bord_patte + fenetre_patte + jeu_fenetre; // face avant du montant et début du plot
x_dos = x_bout_patte + bord_epaisseur;                  // face arrière du montant
x_semelle = x_montant - nervure[0] - 3;                 // avant de la semelle, devant les nervures
z_semelle = -empreinte_profondeur;                      // dessous de la semelle = fond de l'empreinte
z_ecrou_pied = z_semelle + ecrou_pied_hauteur;
z_tete_vis_pied = -socle_epaisseur + pied_lamage[1];   // appui des têtes de vis, au fond des lamages
pied_vis = [for (x = [x_montant + pied_vis_recul[0], x_dos - pied_vis_recul[1]]) for (sy = [-1, 1])
    [x, patte_decalage + sy * pied_vis_ecart]];

// --- Corrections après relecture ----------------------------------------
z_plot = z_appui_tete + plot_hauteur;
z_ecrou_patte = z_plot - ecrou_profondeur - ecrou_epaisseur - jeu_ecrou;
z_ecrou_jonction = z_appui_tete - plateau_epaisseur - jonction_ecrou_profondeur - ecrou_epaisseur - jeu_ecrou;
