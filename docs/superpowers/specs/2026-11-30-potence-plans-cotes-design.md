# Potence photo : plans cotés pour vérifier un tirage

## Pourquoi

Au premier tirage, il a fallu deviner les cotes à mesurer et comparer des
photos. Un plan coté par pièce permet de vérifier un tirage au pied à
coulisse : logement de la tête, plot, cuvette, rainures et semelle.

## Objectifs

- Un plan par pièce (bras, socle, poteau), en SVG, lisible sur GitHub et
  imprimable.
- Seulement les cotes d'ajustement, pas un plan de fabrication complet.
- Les cotes sont calculées à partir de `parametres.scad`, donc le plan suit
  toute modification du modèle.
- Le plan est un fichier texte, relu dans les PR.

Non-objectifs : cotation ISO complète, cartouche, tolérances.

## Approches

- **OpenSCAD** (retenue par l'utilisateur) : les vues sont faites avec
  `projection()` et les cotes avec un module de cotation. Mêmes fichiers et
  mêmes paramètres que les pièces.
- **FreeCAD TechDraw** : vraie mise en plan, mais le fichier `.FCStd` est
  binaire et les cotes ne suivent pas toujours une modification du modèle.
- **CadQuery / build123d** : il faudrait remodéliser les pièces.

## Conception

- **Module de cotation** `scad/cotes.scad` :
  - `cote(a, b, decalage, nom)` : cote linéaire entre deux points 2D, dans
    n'importe quelle direction, avec lignes d'attache, flèches et valeur en
    mm, au centième près et avec une virgule ;
  - `cote_diametre(centre, d, angle, nom)` ;
  - `contour()` : les vues sont tracées en traits (bande de 0,3 mm autour des
    bords), pas en aplats.
  - Chaque cote écrit `ECHO: "COTE <nom> = <valeur>"`, que les tests lisent.
- **Point d'entrée** `support-photo/plans.scad` : il reprend les fichiers de
  la potence, et la variable `plan` choisit la pièce (`bras`, `socle`,
  `poteau`).
- **Vues et cotes :**
  - Bras, vue de dessus :
    - logement : largeur et longueur intérieures, rayon du bout ;
    - Ø de l'ouverture de l'anneau ;
    - trou oblong de la patte : distance à l'axe optique et longueur ;
    - entraxe des vis de jonction.
  - Bras, coupe en long dans l'axe de la patte : épaisseur du plateau,
    hauteur du bord, hauteur du plot au-dessus de l'appui, creux sous la
    partie épaisse de la patte.
  - Socle, vue de dessus :
    - cuvette : longueur et largeur hors tout ;
    - largeur des rainures (pince J8, Jacdac, USB-C) ;
    - empreinte de la semelle et entraxes des vis du pied.
  - Socle, coupe : profondeurs du rebord, du creux et de l'empreinte, et
    épaisseur du socle.
  - Poteau : semelle (longueur, largeur, épaisseur), hauteur totale, entraxe
    des trous de jonction.
- **Génération :**
  - `outils/plans.py` rend chaque plan dans `plans/<pièce>.svg`.
  - Il met les traits en noir sur fond blanc, pour qu'ils restent lisibles
    sur le thème sombre de GitHub.
  - Les SVG sont versionnés, comme les STL.
- **Tests** `tests/test_plans.py` :
  - chaque plan se rend sans erreur et n'est pas vide ;
  - quelques cotes lues dans les ECHO ont la valeur attendue (largeur du
    logement 50,76, ouverture de l'anneau 50,74, rainure J8 18,22, rainure
    Jacdac 11,53) ;
  - les SVG versionnés sont à jour avec le modèle.

## Ce qui reste au constructeur

La mise en page (position des vues et des cotes), les noms internes, la
taille du texte.
