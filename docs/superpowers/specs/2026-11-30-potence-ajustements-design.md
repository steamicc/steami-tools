# Potence photo : ajustements après le premier essai imprimé

## Pourquoi

Le premier tirage (bras, gabarit de carte, socle, poteau) a été essayé le
2026-11-30 :

- l'empreinte de la carte est juste ;
- le logement de la tête est trop grand dans toutes les directions. Les
  cotes horizontales de la tête avaient été estimées sur des photos avec une
  règle, avec une erreur d'environ 10 %. Le corps avait été pris à 22,5 mm
  d'épaisseur au lieu de 17,1 : le plot est 5,4 mm trop haut, la patte s'y
  pose avant que le corps touche le plateau, et la tête pend à sa patte ;
- on ne peut pas brancher la pince pogo de la ST-Link sur J8 (SWD) quand la
  carte est dans le socle ;
- les ergots Jacdac J5 et J6 sont enfermés dans le bord de la cuvette : on
  ne peut pas y brancher de câble.

## Objectifs

1. Logement de la tête recalculé à partir des cotes mesurées au pied à
   coulisse.
2. Pince pogo branchée sur J8 pendant que la carte est posée dans le socle.
3. Câble Jacdac branché sur J5 et J6 pendant que la carte est posée.

Non-objectifs : changer la hauteur de l'objectif, le champ, la cale, ou la
façon de fixer le poteau au socle.

## Cotes mesurées (pied à coulisse, 2026-11-30)

| Cote | Ancienne valeur | Mesure |
|---|---|---|
| Corps : longueur × largeur | 111 × 55 | 100,06 × 49,76 |
| Corps : épaisseur sans l'anneau | 22,5 | 17,08 |
| Anneau : diamètre | 52 | 47,74 |
| Anneau : dépassement sous le corps | 7 | 6,79 (23,87 avec le corps) |
| Patte : largeur × longueur depuis le corps | 18 × 45 | 16,39 × 40,76 |
| Patte : épaisseur au trou | 7,5 | 7,48 |
| Partie épaisse de la patte : longueur, épaisseur | 23 ; 16,7 | 20,18 ; 16,84 |
| Lamage du trou : diamètre, profondeur | ~10 ; non compté | 8,8 ; 4,5 |
| Bout libre de la patte → bord du trou | — | 5,02 |
| Vis d'origine (tête comprise) | M5 × 12 | 15,15 hors tout |
| Pince pogo : longueur fermée, largeur | — | 60,63 ; 16,22 |
| Pince fermée sur la carte : épaisseur ; mâchoire du bas | — | 21,19 ; 5,24 |

Choix faits sans mesure directe (à vérifier au prochain tirage) :

- l'objectif est au centre du bout arrondi (`objectif_depuis_bout` = rayon =
  24,88) : la photo du dessous montre l'anneau concentrique au bout arrondi ;
- la patte est centrée sur le corps (`patte_decalage = 0`) : photo du dessous
  de la tête, et la patte décalée de ~2,5 mm sur le plot du premier tirage ;
- diamètre du trou de patte non mesuré : centre du trou pris à
  5,02 + 5,5 / 2 = 7,77 mm du bout ; le trou oblong du plot (±1,5 mm) absorbe
  l'écart.

## Approches retenues (décisions de l'utilisateur du 2026-11-30)

### Poteau : tout recalculer

Deux façons de corriger la tête :

- A. figer le poteau imprimé et allonger le plot du bras vers l'objectif ;
- B. laisser toute la chaîne se recalculer à partir de la vraie tête.

**Choix : B.** Le poteau se rapproche d'environ 12,6 mm de l'axe optique
(face avant du montant de 109,5 à 96,9 mm). Les trois pièces sont à
réimprimer. Le poteau étant démontable, c'est le cas prévu.

### Pince sur J8 : tourner la carte de 180° dans le socle

J8 est sur le bord de la carte du côté −X du Gerber. Avec la carte tournée de
180° (choix du premier tirage), ce bord fait face au poteau et la pince
fermée (60,6 mm) heurte la semelle d'environ 4 mm. Trois options :

- tourner la carte de 180° ;
- raccourcir la semelle et les nervures ;
- ne rien faire et sortir la carte pour flasher.

**Choix : tourner la carte** (`carte_rotation = 0` en `capteur_rotation = 90`).
J8 passe du côté opposé au poteau. La pince dépasse du socle d'environ 20 mm
dans une rainure ouverte. L'image sort à l'envers. La capture la remet à
l'endroit (`-vf hflip,vflip` dans la commande ffmpeg, documentée dans le
README).

### Jacdac : ouverture à chaque ergot

Une rainure à chaque ergot, ouverte vers le haut, de la taille du connecteur
avec du jeu. Connecteur Jacdac mesuré débranché : 9,53 de large, 5,03
d'épaisseur, 14,15 de long jusqu'au départ du câble.

## Conception

### Tête (bras)

- Paramètres de `parametres.scad` remplacés par les mesures ci-dessus, avec
  la source dans `releves.md`.
- Nouveau paramètre `patte_lamage = 4.5` : la vis serre seulement
  `patte_epaisseur - patte_lamage` (2,98 mm) de patte. L'assertion « vis trop
  courte » en tient compte. La vis d'origine M5 × 12 suffit sans cale (il faut
  8 mm sous la patte : 3 de matière, 4 d'écrou, 1 de dépassement). La M5 × 25
  reste la vis prévue, car elle couvre la cale de 5 mm.
- Plot : `plot_hauteur = tete_epaisseur - patte_epaisseur` = 9,6 mm.
- Le bras, le montant, la semelle et l'empreinte de la semelle se déplacent
  avec `x_trou`, `x_montant`, `x_dos` et `x_semelle`, sans changement de
  formule.

### Carte tournée (socle)

- `carte_rotation` passe à 0 en `capteur_rotation = 90` : le bout arrondi est
  vers +Y, et J8 vers −X, à l'opposé du poteau.
- Le passage USB-C, les connecteurs Grove des V1b, les encoches pour les
  doigts et la poche de batterie suivent le repère de la carte ou restent à
  leur place. Les contrôles existants (`controle_usb`, `controle_grove`,
  `controle_champ`, assertions de la poche de batterie) vérifient qu'ils ne se
  chevauchent pas.

### Rainure de la pince (socle)

- Repère de J8 (Gerber) : `j8_gerber = [-22.57, -34.47]`, `j8_angle = 84`.
  La pince est perpendiculaire à la rangée de pastilles, tournée vers
  l'extérieur de la carte (angle `j8_angle + 90`).
- Rainure de largeur `pince_largeur + 2 × jeu_pince` (16,22 + 2 × 1). Elle
  descend à `z_creux` sous le dessus du socle, ce qui laisse de la place à la
  mâchoire du bas (5,24) et à l'épaisseur du bras inférieur près de
  l'articulation, non mesurée. Elle part de 6 mm à l'intérieur du bord de la
  carte et sort du socle.
- Nouveau contrôle `controle_pince` : un volume simplifié de la pince fermée
  sur J8 (longueur 60,63, largeur 16,22, de `-pcb_epaisseur - 5.24` à
  `-pcb_epaisseur - 5.24 + 21.19`), intersecté avec la potence. Le résultat
  doit être vide.

### Ouvertures Jacdac (socle)

- `jacdac_gerber = [[26.233, 0], [-26.2325, 0]]` (J6, J5). Le connecteur se
  branche perpendiculairement au bord de la carte (±X du Gerber).
- Rainure de largeur `jacdac_largeur + 2 × jeu_jacdac` (9,53 + 2 × 1). Elle
  part de 6 mm à l'intérieur du bord de la carte et va jusqu'à 20 mm au-delà
  du bord. Le câble se relève ensuite par le dessus ouvert.
  - Elle descend sous le circuit de toute l'épaisseur du connecteur plus 1 mm
    (`pcb_epaisseur + jacdac_epaisseur + 1`), sans supposer où se trouve la
    fente dans le connecteur. Cela reste moins profond que le creux de 11 mm.
  - Elle ne sort pas jusqu'au bord du socle : du côté du poteau, la semelle
    commence à environ 64 mm de l'axe.
- Nouveau contrôle `controle_jacdac` : le connecteur modélisé sur chaque ergot
  ne doit pas toucher la potence. Il est modélisé comme une boîte de
  14,15 × 9,53 × 5,03, dont 4 mm recouvrent la carte, et qui descend de
  l'épaisseur entière du connecteur sous le circuit.

## Tests

- Les tests existants restent verts après mise à jour de leurs constantes
  (`Z_APPUI_TETE`, `PATTE_HAUTEUR_PLOT`), dérivées des nouvelles cotes.
- Nouveaux tests :
  - `controle_pince` vide ;
  - J8 du côté opposé au poteau ;
  - `controle_jacdac` vide.
- Les fichiers STL sont régénérés : `gabarit.stl`, `gabarit-carte.stl`,
  `socle.stl`, `poteau.stl` et la cale.

## Ce qui reste au constructeur

- Les noms exacts des modules et des tests.
- Le volume simplifié de la pince et du connecteur Jacdac, tant qu'il
  enveloppe les cotes mesurées.
