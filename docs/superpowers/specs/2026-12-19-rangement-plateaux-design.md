# Rangement : plateaux empilables pour les cartes et les modules Jacdac

Issue : https://github.com/steamicc/steami-tools/issues/33

## Pourquoi

Les cartes STeaMi s'accumulent sur le bureau. On veut les empiler, en attraper une et la mettre au banc (la potence photo) sans
manipuler le circuit. On veut aussi ranger les modules Jacdac après usage, et poser proprement un montage Jacdac sur le banc.

## Objectifs

1. **Un plateau par carte.** La carte V1c y reste en permanence. Le même plateau sert au rangement et au banc.
2. **Une pile compacte** : 13 mm par carte, soit l'épaisseur du plateau. Les composants d'une carte se logent dans l'ouverture du
   plateau du dessus.
3. **USB-C et Jacdac dégagés.** Sur le banc, on branche et on débranche librement. Dans la pile, les câbles déjà branchés le restent ;
   pour en brancher un, on sort le plateau.
4. **Un plateau Jacdac** qui range les modules et porte les montages. Sur le banc, il prend la place d'un plateau de carte.
5. **Le socle, le poteau et le bras déjà imprimés ne changent pas.**

## Non-objectifs

- Brancher ou débrancher un câble dans la pile : il faudrait de grandes ouvertures et une pile plus haute.
- Les batteries : elles se rangent à part (décision de l'utilisateur).
- Les plateaux V1a, V1b et micro:bit.
- Montrer la carte et les modules sur la même image.
- La pince SWD et l'ergot J6 : ils restent au support V1c (demande de l'utilisateur, 2026-12-19, pendant la réalisation).
- Empiler quoi que ce soit au-dessus du plateau Jacdac.

## Anti-objectifs

- Aucun aimant ni acier : le magnétomètre et la boussole du banc seraient faussés.
- Aucune pièce métallique dans les trous des modules Jacdac : ils portent les signaux et l'alimentation du bus.
- Un plateau qu'il faut ajuster ou caler en passant de la pile au banc.

## Approches

- **A. Plein format, 104 × 127 mm : retenue par l'utilisateur.** Chaque plateau se pose directement sur les pions du socle. Un seul
  format et une seule pile, au prix d'environ 130 cm² au sol.
- **B. Compact, environ 75 × 105 mm, avec un adaptateur sur le banc.** Environ 80 cm² au sol, mais une pièce intermédiaire, et un
  format à part pour le plateau Jacdac.
- **Casier à tiroirs : écarté.** Un meuble à imprimer et plus de hauteur, sans avantage sur des plateaux à pions.

## Conception

Repère de `cad/parametres.py` : z = 0 au-dessus du circuit et du socle ; +X vers le poteau ; +Y vers l'USB-C.

### Plateau de carte V1c

- Même encombrement et même épaisseur (13 mm) que `support_v1c`, donc même position de la carte sous la caméra.
- Reprend la cuvette : appui du circuit, jeu, encoches pour les doigts, rainures USB-C et Jacdac (J5 seul, côté −X, le bord libre du banc), et le passage du fil de
  batterie vers la poche du socle.
- **Ouvert de part en part sous la carte.** Il ne reste que le rebord d'appui de 2,5 mm. Le dessous du rebord est dégagé pour les
  composants proches du bord de la carte du dessous.
- **Rebord presque continu.** Il ne s'interrompt qu'à J5, à la prise USB-C et aux encoches pour les doigts. Il passe sous J6, et
  J3 et J4 n'y prennent qu'une entaille de 1 mm (pas de poche Grove : le plateau est réservé à la V1c).
- **Pions du banc** : trou rond et boutonnière aux positions actuelles. Le pion 1 (5 ; −45,66) est sous le bord de la carte :
  la paroi −Y, qui l'entoure, suffit à le caler. Un bossage relevé au-dessus du circuit du dessous s'imprimerait dans le vide.
- **Pions de pile**, distincts de ceux du banc :
  - deux pions (Ø 4, hauteur 3) sur le dessus, dans deux coins libres opposés, avec un trou rond et une boutonnière en dessous ;
  - hors de la carte, des rainures, du tunnel de batterie et des trous du banc ;
  - disposition asymétrique, pour interdire un plateau posé à l'envers.
- **Jacdac branché dans la pile** : le logement du connecteur est ouvert de part en part, sur 19,5 mm au-delà de la carte. C'est la
  longueur du connecteur avec son manchon (18,5 mm) et 1 mm de jeu : il se branche et se retire à plat, carte en place. Au-delà, une
  traverse de 10 mm de long referme le cadre. Elle ne laisse que le passage du câble plat (4,5 × 1,5 mm) : 5,5 mm de large,
  3 mm de profondeur dessus et 1 mm dessous, soit 9 mm de haut sous le câble. Cotes du
  [plan du connecteur](https://github.com/jacdac/jacdac-ddk/blob/main/connector/JACDAC-Connector-by-Yuliang-2020-11-28.pdf).
- **USB-C dans la pile** : rainure de 8,5 mm de profondeur au lieu de 7,5, et dégagement de 1 mm sous le plateau, au-dessus de la
  fiche du dessous. Il reste 3,5 mm de matière.
- **Pas de clip** : la carte est posée dans sa cuvette, comme dans le support actuel. Des clips gêneraient l'empilage. Le plateau se
  porte à peu près à plat.
- **Prise en main** : par les bords, sans encoche (décision pendant la réalisation : alignées dans la pile, elles n'offraient pas
  de prise). Une zone plate d'au moins 30 × 8 mm sur la face +Y reçoit une
  étiquette, lisible dans la pile.

Jeux dans la pile, au pas de 13 mm :

| Élément du dessous | Haut | Élément du dessus | Bas | Jeu |
|---|---|---|---|---|
| Écran | +6 | connecteur de batterie | +7,67 | 1,67 mm |
| Connecteur Jacdac (enveloppe prudente) | +5,03 | connecteur Jacdac | +6,37 | 1,34 mm |
| Fiche USB-C (sous le circuit) | 0 | dégagement sous le plateau | +1 | 1 mm |

### Plateau Jacdac

Une table percée sur une jupe, de même encombrement que le plateau de carte : dessus à z = 0, table de 4 mm, hauteur totale de
13 mm. Il va **en haut de la pile** : les boutons peuvent ainsi dépasser librement, quelle que soit leur hauteur.

- Les 9 mm libres sous la table logent l'écran (6 mm) et les connecteurs de la carte du dessous. La jupe laisse passer leurs câbles, et s'ouvre sur les
  côtés ±X pour soulever la table du bout des doigts.
- Mêmes trous que le plateau de carte, pour le banc et pour la pile. Aucun pion de pile sur le dessus.
- **Grille de trous au pas de 10 mm**, 10 colonnes × 12 rangées. C'est le pas des trous de fixation du format EC30.
- **Picots amovibles en plastique**, enfoncés seulement où il en faut. Des picots fixes sur toute la grille bloqueraient les
  connecteurs, qui sortent dans l'axe des trous. Chaque picot a trois parties :
  - une tige serrée dans la table, de 4 mm de long au plus, fendue pour faire ressort (les tiges pleines entraient mal, 2026-12-24) ;
  - une collerette (Ø 5 au plus) qui porte le module 6 mm au-dessus de la table, pour laisser passer le connecteur ;
  - un téton d'environ Ø 2,9 pour le trou de 3,1 mm du module.
- Deux picots en diagonale suffisent par module. Ils peuvent rester sur le module.
- **Potelets amovibles**, même tige, pour enrouler les câbles.
- Picots et potelets s'impriment couchés sur un méplat, sans support : debout, ils cassaient entre deux couches.
- Rangement du kit A, en trous occupés (entraxe + 1 dans chaque sens) :

| Rangées | Modules | Colonnes |
|---|---|---|
| 1 à 3 | curseur (6 × 3), bouton rotatif (4 × 3) | 10 |
| 4 à 6 | bouton carré (4 × 3), lumière (3 × 3), aimant (3 × 3) | 10 |
| 7 à 10 | anneau (4 × 4), second bouton carré (4 × 3) | 8 |
| 11 et 12 | câbles, et concentrateur s'il y tient | 10 |

Sur le banc, la caméra voit environ 95 × 116 mm de la table. La carte STeaMi reste dans son plateau, à côté, reliée par le câble.

### Hauteurs de la V1c

Le STEP de la carte (`V1c-IndC/STEP` de https://github.com/steamicc/steami-reference-design) va de z = −5,33 (connecteur de batterie,
dessous) à +5 (D-PAD, dessus). L'écran n'y figure pas : on garde les 6 mm mesurés. Aucun composant à moins de 7 mm du bord du
connecteur micro:bit, au-dessus duquel passe le bossage du pion 1 du plateau Jacdac.

### Sources des cotes Jacdac

- Format EC30 : trous de 3,1 mm au pas de 10 mm, contour à 2,5 mm des trous, connecteurs dépassant de 1,5 mm
  (https://github.com/jacdac/jacdac-docs/blob/main/src/pages/ddk/design/ec30.mdx).
- Format de chaque module : https://github.com/jacdac/jacdac/tree/main/devices/kittenbot. Le concentrateur n'en déclare pas.
- Connecteur : 14,15 × 9,53 × 5,03 mm, mesuré le 2026-11-30 (`releves.md`).

### Cotes reprises de la potence

Décision de l'utilisateur (2026-12-19) : le matériel n'est pas disponible, on garde les cotes de la potence pour le Jacdac et
l'USB-C. Certaines y sont des estimations. Le modèle prend donc des marges, et les essais les vérifient :

| Cote | Origine | Si elle est fausse |
|---|---|---|
| Recouvrement du connecteur Jacdac sur la carte, 4 mm | estimation ; 5,5 mm au plus d'après le plan | sans effet sur le logement, dimensionné pour un connecteur sorti de la carte |
| Hauteur du connecteur par rapport au circuit | inconnue, enveloppe de 5,03 mm des deux côtés | sans risque, c'est le pire cas |
| Câble Jacdac, 4,5 × 1,5 mm | plan du fabricant, non mesuré sur nos câbles | `passage_cable` et `encoche_cable` à ajuster |
| Fiche USB-C, 10 × 6,5 mm | volume de contrôle, non mesuré | rainure à approfondir, jusqu'à 1,5 mm de plus |

**À confirmer aussi sur pièce** : les modules réels suivent le catalogue ; les cotes du concentrateur. S'il ne tient pas dans les rangées 11 et 12, son support sera dessiné après mesure, hors de ce
travail.

## Livrables

- Modèles build123d dans `support-photo/cad/`, avec leurs cotes dans `Params`. `support_v1c` reste disponible.
- STL, STEP et plans cotés, produits par `cad.exporter` : plateau de carte, plateau Jacdac, picot, potelet et éprouvette.
- L'**éprouvette** : quelques trous de la table à des jeux différents, un pion de pile avec son trou, et un morceau du bord −X avec le logement
  du connecteur J5 et sa traverse.
- README : impression, usage et ordre des essais.

Toutes les pièces s'impriment sans support.

## Contrôles

Tests automatiques :

- le plateau de carte et le plateau Jacdac vont dans le socle sans le toucher, et sont bien calés par ses pions ;
- deux plateaux de carte empilés, cartes, fiches USB-C et connecteurs Jacdac en place : aucune collision ;
- plateau Jacdac posé sur un plateau de carte équipé de la même façon : aucune collision ;
- la carte est à la même position que dans `support_v1c` ;
- chaque pièce est d'un seul tenant, et les STL, STEP et plans sont à jour ;
- les modules du tableau ci-dessus tiennent sur la grille sans se chevaucher.

Essais sur pièce, dans cet ordre, avant toute série :

1. éprouvette et quelques picots, avec la carte, un câble Jacdac et un module, pour choisir les jeux ;
2. un plateau de carte, essayé sur le banc ;
3. un second plateau, pour essayer la pile avec les câbles branchés ;
4. le plateau Jacdac ;
5. la série.

## Ce qui reste au constructeur

La position exacte des pions de pile, la forme du dégagement sous le rebord, des encoches et des nervures, le profil et le sens
d'impression des picots, les noms des modules et des paramètres, et la découpe des tâches.
