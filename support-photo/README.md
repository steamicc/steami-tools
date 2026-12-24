# Potence photo STeaMi

Potence imprimée en 3D qui tient la tête d'une caméra de document à 116 mm
au-dessus d'une carte STeaMi posée à plat. Chaque photo a ainsi le même
cadrage, et la carte se change en quelques secondes.

## Sommaire

- [Principe](#principe)
- [Matériel](#matériel)
- [Impression](#impression)
- [Montage](#montage)
- [Réglage de la hauteur](#réglage-de-la-hauteur)
- [Prise de vue](#prise-de-vue)
- [Flasher en SWD, carte posée](#flasher-en-swd-carte-posée)
- [Câble Jacdac](#câble-jacdac)
- [Plans cotés et STEP](#plans-cotés-et-step)
- [Modifier le modèle](#modifier-le-modèle)
- [Tests](#tests)
- [Essais des capteurs](#essais-des-capteurs)
- [Rangement des cartes et des modules Jacdac](#rangement-des-cartes-et-des-modules-jacdac)

## Principe

La potence sert de banc de test : la caméra contrôle visuellement la carte
pendant les essais des briques logicielles. Elle se compose de trois pièces
assemblées une fois pour toutes, et d'un support interchangeable propre à
chaque type de carte :

- **le bras** (`stl/gabarit.stl`) : une empreinte de la tête de caméra. La
  tête y repose à plat, côté objectif, ce qui garantit son horizontalité.
  L'anneau lumineux passe par l'ouverture ronde. La patte de la tête est vissée
  sur le plot, avec un écrou captif.
- **le poteau** (`stl/poteau.stl`) : il porte le bras. Il se termine en bas
  par une semelle emboîtée dans le socle et vissée par le dessous. C'est la
  seule pièce qui fixe la hauteur de la caméra : en cas d'erreur de hauteur,
  il suffit de le réimprimer.
- **le socle** (`stl/socle.stl`) : il remplit tout le champ de la caméra et
  sert de fond aux photos. Il est commun à toutes les cartes.
  - Un logement, ouvert du côté opposé au poteau et du côté du bout arrondi
    de la carte, reçoit le support de la carte.
  - Deux pions placent le support au dixième de millimètre.
  - Dans la bande du bas du champ, deux creux reçoivent les repères du banc :
    une boussole Ø 20 et un niveau à bulle 32 × 7.
  - La batterie LiPo se range dans une poche hors du champ.
  - Il n'y a ni aimant ni acier près de la carte, pour ne pas fausser le
    magnétomètre ni la boussole.
- **le support V1c** (`stl/support-v1c.stl`) : il se pose dans le logement,
  sur les pions, et tient par son poids. La carte se pose dans sa cuvette et
  repose par les bords du circuit sur un rebord.
  - Le creux sous la carte loge les composants du dessous (buzzer de la V1c,
    connecteurs Grove de la V1b).
  - Des rainures laissent passer le câble USB-C, la pince SWD sur J8 et un
    câble Jacdac sur J5 ou J6, carte posée.
  - Le fil de la batterie rejoint la poche du socle par un tunnel.
  - D'autres supports (V1a, V1b, micro:bit, V2, V1c « usine » avec pointes
    pogo) se poseront sur les mêmes pions.

Le bras sert aussi de **gabarit d'essai** : l'imprimer en premier permet de
vérifier l'ajustement de la tête avant de lancer le socle et le poteau,
plus longs à imprimer. De même, `stl/gabarit-carte.stl` reproduit la cuvette seule (toute la
épaisseur du support, 6 mm autour de la carte) pour vérifier l'ajustement de la
carte.

Les cotes de la tête et de la carte, et leur origine, sont dans
[`releves.md`](releves.md). La conception est décrite dans
[`docs/superpowers/specs/2026-11-27-support-photo-design.md`](../docs/superpowers/specs/2026-11-27-support-photo-design.md),
et les ajustements après le premier tirage (tête mesurée au pied à coulisse,
pince SWD, Jacdac) dans
[`docs/superpowers/specs/2026-11-30-potence-ajustements-design.md`](../docs/superpowers/specs/2026-11-30-potence-ajustements-design.md).
Les pièces du premier tirage (avant le 2026-11-30) sont toutes à réimprimer :
la tête réelle est plus petite que celle des premières cotes, et le poteau se
rapproche de l'objectif avec elle. Le support interchangeable
([`docs/superpowers/specs/2026-11-30-support-interchangeable-design.md`](../docs/superpowers/specs/2026-11-30-support-interchangeable-design.md))
ne demande de réimprimer que le socle et le support : le poteau et le bras ne
changent pas.

## Matériel

- 7 vis M5 × 25 à tête cylindrique : une pour la patte, deux pour fixer le
  bras sur le poteau, quatre pour fixer le poteau sur le socle ;
- 7 écrous M5 ;
- sans cale, la vis d'origine de la patte (M5 × 12) suffit : sa tête descend
  de 4,5 mm dans le lamage de la patte ;
- du filament **gris mat** pour le socle, qui sert de fond aux photos.

## Impression

| Pièce | Fichier | Position | Supports |
|---|---|---|---|
| Bras (gabarit) | `stl/gabarit.stl` | à plat, plateau sur le plateau d'impression | aucun |
| Socle | `stl/socle.stl` | à plat, dessus vers le haut | aucun |
| Support V1c | `stl/support-v1c.stl` | à plat, dessous sur le plateau d'impression | aucun |
| Poteau | `stl/poteau.stl` | debout, semelle sur le plateau d'impression | aucun |
| Essai de la cuvette | `stl/gabarit-carte.stl` | à plat | aucun |
| Cales | `stl/cale-1.stl` à `stl/cale-5.stl` | à plat | aucun |

Les fentes des écrous et le tunnel de la batterie sont des ponts de moins de
9 mm, les plafonds des lamages sous le socle des ponts de 10 mm (lamages de
6 mm de profondeur pour des têtes de 5 mm). Le socle mesure environ 182 × 158 × 16 mm, le support V1c
104 × 127 × 13 mm, le poteau environ
55 × 44 × 120 mm.

## Montage

1. Glisser un écrou M5 dans chacune des quatre fentes du bas du poteau
   (ouvertes sur les côtés), puis emboîter la semelle dans l'empreinte du
   socle. La paroi de l'empreinte retient les écrous.
2. Sans retourner l'ensemble, faire dépasser l'arrière du socle du bord de la
   table d'environ 30 mm, puis visser les quatre vis M5 × 25 par le dessous.
   Couché sur un côté, l'ensemble laisserait les écrous glisser hors de l'axe
   des vis. Les têtes se logent dans les lamages : le socle reste à plat sur
   la table.
3. Glisser un écrou M5 dans chacune des deux fentes du haut du poteau
   (ouvertes vers l'arrière).
4. Poser le bras sur le poteau, plot au-dessus du poteau, et le fixer avec
   deux vis M5 × 25 par les deux trous lamés du plot.
5. Glisser un écrou M5 dans la fente au bout du plot.
6. Détacher la tête de caméra de son bras articulé. Poser la cale choisie
   dans l'empreinte (voir ci-dessous), puis la tête, objectif vers le bas,
   câble passé par l'ouverture du pont. Poser la rondelle de la cale sur le
   plot, sous la patte.
7. Visser la patte avec une vis M5 × 25, sans forcer : la tête doit
   rester à plat dans l'empreinte.
8. Poser le support de la carte dans le logement du socle, trou rond et
   boutonnière sur les deux pions. Il n'a pas besoin d'être fixé. Pour
   changer de type de carte, soulever le support et poser l'autre.
9. Poser la boussole et le niveau à bulle dans leurs creux, en bas du champ.
   Les creux sont aussi profonds que les objets (8 et 7 mm, estimés) : ils
   affleurent, et restent dans l'image à la hauteur nominale de 116 mm. Mesurer
   les objets à réception et corriger `reperes_hauteur` si besoin.

## Réglage de la hauteur

La potence est dessinée pour 113 mm entre la face vitrée de l'objectif et le
dessus du circuit, sans cale. La **cale de 3 mm** donne la hauteur nominale de
116 mm, celle du cadrage d'origine (objectif à 120 mm de la table, circuit de
la V1c posée à ~4 mm). Les autres cales corrigent dans les deux sens, de 114 à
118 mm. Chaque cale comporte une plaque au contour de la tête et
une rondelle pour la patte, de même épaisseur.

Pour un écart de plus de 2 mm, modifier `objectif_carte` ou `marge_cale` dans
`cad/parametres.py`, régénérer les fichiers et réimprimer **le poteau seul** :
le socle ne dépend pas de la hauteur. Il couvre le champ de la caméra jusqu'à
`objectif_carte = 126`, soit 10 mm de plus que la hauteur nominale ; au-delà,
une vérification demande d'agrandir le socle.

## Prise de vue

La caméra apparaît comme `/dev/video4` (MJPEG jusqu'à 3264 × 2448). Garder
l'exposition automatique et laisser 60 images de chauffe :

```bash
ffmpeg -f v4l2 -input_format mjpeg -video_size 3264x2448 -i /dev/video4 \
  -vf "select=gte(n\,60),hflip,vflip,format=yuvj420p" -frames:v 1 -y photo.jpg
```

Le grand côté de l'image suit la carte. Le bout arrondi de la carte apparaît
à droite. Depuis le 2026-11-30, la carte est posée dans l'autre sens qu'au
premier tirage (retournée à plat de 180°) pour que la pince SWD atteigne J8
du côté opposé au poteau : `hflip,vflip` remet l'image dans le sens des
captures précédentes. La poche de la batterie a suivi : elle est du côté du
connecteur micro:bit, d'où sort le fil.

## Flasher en SWD, carte posée

J8 (SWD de la puce d'interface DAPLink, un STM32F103 : bootloader et firmware DAPLink) est au bord de la carte, du côté opposé au poteau. La
pince pogo (pas de 1,27 mm) de la ST-Link se ferme sur ce bord : sa mâchoire
du bas passe dans la rainure du support V1c, et la pince dépasse du socle d'environ
20 mm. Un test (`test_pince_et_jacdac_dans_la_potence`) vérifie qu'une pince de
60,63 × 16,22 mm, fermée sur la carte, ne touche aucune pièce.

## Câble Jacdac

Les ergots Jacdac J5 et J6, de part et d'autre de l'écran, restent
accessibles : une rainure ouverte vers le haut loge le connecteur branché
(14,15 × 9,53 × 5,03 mm, avec 1 mm de jeu) sur 20 mm au-delà du bord de la
carte. Le câble se relève ensuite. Le même test le vérifie.

## Plans cotés et STEP

Un plan par pièce donne les cotes à vérifier au pied à coulisse sur un
tirage : logement de la tête, plot, cuvette, rainures, logement du support,
pions, repères, empreinte et semelle. Ce ne sont pas des plans de fabrication
complets.

- [`plans/bras.svg`](plans/bras.svg) : vue de dessus et coupe en long ;
- [`plans/socle.svg`](plans/socle.svg) : logement, pions, repères, empreinte du poteau, coupe dans l'axe optique ;
- [`plans/support.svg`](plans/support.svg) : support V1c, avec cuvette, rainures, trou rond et boutonnière, et coupe ;
- [`plans/poteau.svg`](plans/poteau.svg) : vue de côté, coupes du dessus et de la semelle ;
- [`plans/plateau-carte.svg`](plans/plateau-carte.svg) et [`plans/plateau-jacdac.svg`](plans/plateau-jacdac.svg) : plateaux de rangement.

Chaque pièce existe aussi en **STEP** (`step/*.step`), à la géométrie exacte, pour
l'ouvrir dans une CAO (FreeCAD, Onshape, Fusion…) ou la combiner avec un modèle de
la carte.

Les cotes sont calculées à partir de `cad/parametres.py`. Après une modification
du modèle, régénérer les STL, les STEP et les plans (commande ci-dessous). Un test
vérifie qu'ils sont à jour.
Les valeurs des cotes de chaque plan sont relevées dans `plans/<pièce>.cotes.json`.

```bash
cd support-photo && ~/venvs/build123d/bin/python -m cad.exporter
```

## Modifier le modèle

Le modèle est écrit en Python avec [build123d](https://build123d.readthedocs.io)
(noyau OpenCascade). Il a remplacé le modèle OpenSCAD d'origine le 2026-11-30,
sans changer la forme des pièces : voir
[`docs/superpowers/specs/2026-11-30-potence-build123d-design.md`](../docs/superpowers/specs/2026-11-30-potence-build123d-design.md).
Il demande Python 3.11 à 3.14 ; la CI utilise la 3.13, comme les autres dépôts steamicc.
Toutes les dépendances sont épinglées dans `requirements.txt` :

```bash
uv venv --python 3.13 ~/venvs/build123d
VIRTUAL_ENV=~/venvs/build123d uv pip install -r requirements.txt
```

| Fichier | Rôle |
|---|---|
| `cad/parametres.py` | toutes les cotes (`Params`), avec leur origine, et les grandeurs dérivées |
| `cad/verifications.py` | vérifications communes à toutes les pièces |
| `cad/carte.py` | placement de la carte, cuvette et volumes de contrôle (pince, Jacdac, USB-C, Grove) |
| `cad/support.py` | support V1c et essai de la cuvette |
| `cad/socle.py`, `cad/poteau.py` | socle commun, poteau |
| `cad/tete.py`, `cad/cale.py` | bras (empreinte de la tête), cales |
| `cad/plateau.py` | plateau de rangement d'une carte, pions de pile |
| `cad/jacdac.py` | plateau Jacdac, picots, potelets, rangement du kit A |
| `cad/potence.py` | potence assemblée, champ de la caméra |
| `cad/plans.py`, `cad/exporter.py` | plans cotés, export des STL, STEP et plans |
| `cad/carte_contour.json` | contour de la carte, généré |
| `outils/illustration_potelets.py` | illustration des potelets (`images/potelets.webp`), d'après les STL |

Exporter toutes les pièces (STL et STEP) et les plans :

```bash
cd support-photo && ~/venvs/build123d/bin/python -m cad.exporter   # ou --stl, --step, --plans
```

Une variante se crée sans toucher au fichier, par exemple une cale de 3 mm :
`replace(PARAMS, cale_epaisseur=3)` (module `dataclasses`). Des vérifications
arrêtent la construction si une cote rend la pièce inutilisable : vis trop
courte, creux trop profond pour le support, support trop épais pour le socle,
socle plus petit que le champ, repère hors de l'image ou sur le logement, vis
trop près du magnétomètre, poteau ou semelle dans le champ, empreinte du poteau
sur la poche de batterie.

Le contour de la carte vient du Gerber `donnees/STeaMi.GKO` du dépôt
[steami-reference-design](https://github.com/steamicc/steami-reference-design)
(licence BSD-2-Clause, voir `donnees/LICENCE-reference-design.txt`). Pour le
régénérer :

```bash
python3 outils/gerber_contour.py donnees/STeaMi.GKO cad/carte_contour.json
```

## Tests

Les tests construisent chaque pièce et interrogent directement la géométrie :
passages du câble, trous de vis, emboîtement du poteau et du support, pions,
cales, pince SWD, Jacdac, et surtout qu'**aucune partie de la potence n'entre
dans le champ de la caméra**. D'autres vérifient que les STL, STEP et plans
versionnés sont à jour. La CI de steami-tools les lance à chaque PR (job `modele`).

```bash
cd support-photo && ~/venvs/build123d/bin/python -m pytest -q tests
```

Prévoir environ six minutes.

## Essais des capteurs

Le dossier [`essais/`](essais/) rassemble des programmes pour la carte, à
lancer sous la potence afin de valider ses capteurs sur la photo :

- [`essais/reference_ble/`](essais/reference_ble/) : compare la température
  et l'humidité de la carte à celles d'un thermo-hygromètre Xiaomi
  LYWSD03MMC (micrologiciel pvvx) reçues par BLE.

## Rangement des cartes et des modules Jacdac

Des plateaux au format du logement du socle rangent le matériel et vont tels
quels sur le banc, à la place du support V1c. La conception est décrite dans
[`docs/superpowers/specs/2026-12-19-rangement-plateaux-design.md`](../docs/superpowers/specs/2026-12-19-rangement-plateaux-design.md).

**Ces pièces n'ont pas encore été essayées** : commencer par les éprouvettes,
et ne lancer la série qu'après l'essai de deux plateaux.

| Pièce | Fichier | Position | Quantité |
|---|---|---|---|
| Éprouvette Jacdac | `stl/eprouvette-jacdac.stl` | à plat | 1 |
| Éprouvette des trous | `stl/eprouvette-trous.stl` | à plat, pion vers le haut | 2 |
| Plateau de carte | `stl/plateau-carte.stl` | à plat, pions vers le haut | 1 par carte |
| Plateau Jacdac | `stl/plateau-jacdac.stl` | table sur le plateau d'impression, jupe vers le haut | 1 par kit |
| Picot | `stl/picot.stl` | couché, sur son méplat | 2 par module |
| Potelet | `stl/potelet.stl` | couché, sur son méplat | 2 pour les câbles |

Aucune pièce ne demande de supports. Les picots et les potelets s'impriment
couchés, sur un méplat : les couches suivent leur longueur, et ils ne cassent
plus à la jonction de deux couches comme debout. Leur tige est fendue : au
repos, elle dépasse le trou de 0,1 mm par côté (`serrage_tige`), et ses deux
moitiés se resserrent à l'enfoncement.

### Plateau de carte

La carte V1c y reste en permanence, simplement posée : porter le plateau à peu
près à plat. Les plateaux s'empilent tous dans le même sens, au pas de 13 mm.
Le dessous est ouvert, et les composants d'une carte se logent dans le plateau
du dessus.

- Le câble USB-C et un câble Jacdac sur J5 peuvent rester branchés dans la
  pile. Pour en brancher un, sortir d'abord le plateau.
- J6 et la pince SWD ne sont pas accessibles : utiliser le support V1c.
- Réservé à la V1c : le rebord ne laisse que la place de J3 et J4, pas celle des
  connecteurs Grove de la V1b.
- La batterie se range à part. Sur le banc, son fil passe toujours vers la
  poche du socle.
- Un creux de 30 × 9 mm, à côté de la prise USB-C, reçoit une étiquette visible
  dans la pile.

### Plateau Jacdac

La table est percée tous les 10 mm, le pas des trous de fixation des modules au
format [EC30](https://github.com/jacdac/jacdac-docs/blob/main/src/pages/ddk/design/ec30.mdx).
Enfoncer deux picots par module, en diagonale, puis poser le module dessus.
Laisser libres les trous dans l'axe des connecteurs.

- **Ne jamais mettre de vis ni de pièce métallique dans les trous des
  modules** : ils portent les signaux et l'alimentation du bus.
- Dans la pile, ce plateau se place **en haut** : rien ne s'empile au-dessus.
- Sur le banc, il remplace le plateau de carte. La carte STeaMi reste dans son
  plateau, à côté, reliée par le câble Jacdac.
- Un kit A de KittenBot tient sur les dix premières rangées. Les deux dernières
  servent aux câbles, enroulés sur les potelets.

Pour ranger un câble Jacdac sur le plateau, planter deux potelets dans les
dernières rangées, comme des picots, et enrouler le câble autour des deux. La
tête retient les spires.

![Deux potelets plantés dans l'avant-dernière rangée, câble enroulé autour, et vue de côté d'un potelet](images/potelets.webp)

L'image se régénère avec `outils/illustration_potelets.py`, d'après les STL :
la table et les potelets en viennent, le câble est dessiné.

### Ordre des essais

1. Imprimer l'éprouvette Jacdac, deux éprouvettes des trous et quelques picots.
   - Poser la carte sur l'éprouvette Jacdac, câble branché sur J5 : le connecteur
     ne doit pas toucher la traverse, et doit pouvoir se retirer à plat. Le câble
     doit tenir dans son passage de 5,5 mm (`passage_cable`).
   - Enfoncer un picot dans chaque trou **par la face qui était sur le plateau
     d'impression**, comme sur la table, imprimée à l'envers (1 à 5 encoches : 0 ;
     0,05 ; 0,1 ; 0,15 ; 0,2 mm de jeu par côté). Avec la tige fendue, il doit
     s'enfoncer à la main dans le trou 3, celui de la table, et y tenir quand on
     retourne l'éprouvette. S'il force, réduire `serrage_tige` ; s'il tombe,
     l'augmenter.
   - Emboîter le pion d'une éprouvette dans le trou de l'autre : il doit entrer
     sans forcer. Sinon, augmenter `jeu_pion`.
   - Le premier essai (2026-12-22) a retenu le trou 3, soit 0,1 mm, valeur de
     `jeu_tige`. Mais les picots pleins, imprimés debout, entraient mal dans la
     table (2026-12-24) : d'où la tige fendue. Après un changement de
     `serrage_tige` ou de `jeu_tige` (`cad/parametres.py`), **régénérer les
     fichiers avant d'imprimer** : `~/venvs/build123d/bin/python -m cad.exporter`.
2. Imprimer un plateau de carte et l'essayer sur le banc.
3. Imprimer un second plateau et essayer la pile, câbles branchés.
4. Imprimer le plateau Jacdac.
5. Lancer la série.
