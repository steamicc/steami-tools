# Relevés pour la potence photo

Valeurs utilisées dans `cad/parametres.py`. Repère de la potence :
origine sur l'axe optique au niveau du dessus du circuit de la carte, +X de
l'objectif vers la patte de la tête (vers le montant), +Z vers le haut.
Repère du Gerber : centre du bout arrondi de la carte à l'origine, +Y vers le
bout arrondi, vu de dessus.

| Valeur | Mesure | Source | Date |
|---|---|---|---|
| Champ de la caméra | 140,6 × 105,4 mm, objectif à ~120 mm de la table (23,2 px/mm à 3264 × 2448) | capture d'une règle, graduations analysées | 2026-11-27 |
| Corps de la tête | 100,06 × 49,76 mm, bout arrondi de rayon 24,88 (demi-largeur) ; une estimation sur photo donnait ~111 × 55 | pied à coulisse | 2026-11-30 |
| Épaisseur du corps | 17,08 mm sans l'anneau (`tete_epaisseur`) ; les photos donnaient 22,5, d'où un plot 5,4 mm trop haut au premier tirage | pied à coulisse | 2026-11-30 |
| Objectif | au centre du bout arrondi, à 24,88 mm du bout (choix : l'anneau paraît concentrique au bout arrondi sur la photo du dessous, non mesuré) | photo du dessous | 2026-11-30 |
| Anneau lumineux | Ø 47,74 mm ; 23,87 mm corps et anneau compris, soit 6,79 mm sous le corps | pied à coulisse | 2026-11-30 |
| Patte | 16,39 × 40,76 mm depuis le corps ; 7,48 mm d'épaisseur à l'endroit du trou (`patte_epaisseur`) ; 16,84 mm d'épaisseur sur les 20,18 premiers mm depuis le corps, où passe le câble (`fenetre_patte`) | pied à coulisse | 2026-11-30 |
| Décalage de la patte | aucun : la patte est centrée sur le corps (`patte_decalage = 0`, choix) ; au premier tirage, prévu à 2,5 mm, elle tombait 2,5 mm à côté du plot | photo du dessous, premier tirage | 2026-11-30 |
| Trou de la patte | lamage Ø 8,8 mm, 4,5 mm de profondeur (`patte_lamage`) ; bord du trou à 5,02 mm du bout libre ; Ø du trou non mesuré, pris à 5,5 (centre à 7,77 mm du bout) | pied à coulisse | 2026-11-30 |
| Vis d'origine | M5 × 12 (15,15 mm hors tout), tête cylindrique fendue : suffit sans cale grâce au lamage | pied à coulisse | 2026-11-30 |
| Sens du capteur | grand côté de l'image perpendiculaire à l'axe de la tête : `capteur_rotation = 90` (le grand côté du champ suit Y) | capture avec une gomme posée côté patte : elle apparaît sur un grand côté | 2026-11-27 |
| Carte dans l'image | carte posée bout arrondi vers +Y et connecteur micro:bit vers −Y (Gerber non tourné, `carte_rotation = 0`) : J8 est du côté opposé au poteau ; la capture retourne l'image (`hflip,vflip`), qui garde le sens des captures précédentes | choix de l'utilisateur (pince SWD sur J8) | 2026-11-30 |
| Fiche USB-C | à ~16° de l'axe +Y du Gerber, vers −X du Gerber (`usb_angle = 16`) ; passage de 14 mm (`usb_largeur`) | capture règle + carte | 2026-11-27 |
| Fil de batterie | sort sous la carte, côté connecteur micro:bit ; longueur 13 cm | captures et utilisateur | 2026-11-27 |
| Batterie LiPo | ~40 × 20 × 10 mm (`batterie = [40, 20, 10]`) | utilisateur | 2026-11-27 |
| Épaisseur de la carte (V1c) | 10 mm au total : support d'écran 6 mm dessus, circuit 1,6 mm, buzzer 3 mm dessous (composant le plus épais) | utilisateur | 2026-11-27 |
| Dessous de la V1b | deux connecteurs Grove au bord, de part et d'autre de la partie ronde (Gerber : 14 < \|x\| < 34, −21 < y < −3) ; prise USB-C sous le circuit | photo du dessous | 2026-11-27 |
| Hauteur objectif → carte | 116 mm jusqu'au dessus du circuit (objectif à 120 mm de la table, circuit de la V1c posée à 10 − 6 = 4 mm) | utilisateur + calcul | 2026-11-27 |
| Hauteurs de la V1c | de −5,33 mm (connecteur de batterie J1, dessous) à +5 mm (D-PAD, dessus), depuis le dessus du circuit ; l'écran, absent du modèle, reste à 6 mm | `V1c-IndC/STEP` de steami-reference-design | 2026-12-19 |
| Bout micro:bit de la V1c | aucun composant à moins de 7 mm du bord | `V1c-IndC/Pick and Place` de steami-reference-design | 2026-12-19 |
| Jeu des picots | trou 3 de `eprouvette-trous` (0,1 mm par côté) : le picot entre et sort sans forcer ; le trou 2 (0,05 mm) oblige à forcer pour le sortir | essai d'insertion, picot enfoncé par la face posée sur le plateau d'impression | 2026-12-22 |
| Picots pleins dans la table | imprimés debout, ils demandent des supports, cassent facilement et s'enfoncent mal dans la table, au même jeu que le trou 3 ; d'où les picots couchés à tige fendue | essai de la table imprimée, avec des modules KittenBot | 2026-12-24 |
| Câble Jacdac | câble plat de 4,5 × 1,5 mm ; connecteur de 9,5 × 4,65 mm, 18,5 mm de long avec son manchon ; carte engagée de 5,5 mm au plus ; non vérifié sur nos câbles | github.com/jacdac/jacdac-ddk, `connector/JACDAC-Connector-by-Yuliang-2020-11-28.pdf` | 2026-12-19 |
| Modules Jacdac (EC30) | trous de 3,1 mm au pas de 10 mm, bord à 2,5 mm des trous, connecteurs dépassant de 1,5 mm ; non vérifié sur les modules | github.com/jacdac/jacdac-docs, `ddk/design/ec30.mdx` ; formats : github.com/jacdac/jacdac, `devices/kittenbot` | 2026-12-19 |
