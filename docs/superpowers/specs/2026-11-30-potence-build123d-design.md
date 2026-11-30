# Potence photo : migration d'OpenSCAD vers build123d

## Pourquoi

La potence (banc de test) est modélisée en OpenSCAD 2021.01. Ses limites
gênent à mesure que le banc grandit :

- **lenteur** : moteur CGAL, environ 9 minutes de tests ;
- **pas d'export STEP** : impossible de combiner les pièces avec un modèle 3D
  de la carte dans une vraie CAO, ce qui servira pour le futur support d'usine ;
- **plans cotés** : faits avec un module de cotation écrit à la main ;
- **tests indirects** : chaque contrôle lance OpenSCAD et lit ses messages.

L'essai du 2026-11-30 a réécrit le support V1c en build123d 0.13 :

- la pièce sort identique (même boîte, volume à 0,0006 % près) ;
- elle se construit 2,6 fois plus vite ;
- elle s'exporte en STEP, et les cotes intégrées de build123d fonctionnent.

L'utilisateur a choisi build123d plutôt que CadQuery : style « objet moins
objet » proche du modèle actuel, mise en plan cotée intégrée, objets Python
simples à tester.

## Objectifs

1. Toutes les pièces en build123d (Python) : bras, socle, support V1c, poteau,
   cales, gabarit de cuvette. Chaque pièce est **équivalente** à sa version
   OpenSCAD.
2. Les contrôles et assertions actuels deviennent des tests pytest qui
   interrogent directement la géométrie. Exemple : le volume d'une
   intersection est nul.
3. Plans cotés (bras, socle, support, poteau) générés avec les outils de mise
   en plan de build123d, avec les mêmes cotes et des valeurs à la virgule.
4. Export STEP de chaque pièce, à côté des STL.
5. Une fois la migration vérifiée, OpenSCAD est retiré du support photo.

## Non-objectifs

- Aucune modification de forme pendant la migration. Les corrections en
  attente (par exemple les mineurs différés des PR précédentes) passent dans
  des PR séparées, après la bascule.


## Anti-objectifs

- Une période où deux modèles divergent : pendant la migration, l'OpenSCAD
  reste la référence et n'est pas modifié. Un test compare chaque pièce
  migrée à son STL de référence.
- Des cotes saisies en dur dans le code des pièces : elles restent dans un
  seul module de paramètres.

## Approches envisagées

- **Tout réécrire d'un coup.** Écartée : une seule grosse PR, difficile à
  relire et à vérifier pièce par pièce.
- **Retenue : migration progressive, une PR par groupe de pièces.**
  OpenSCAD reste en place et sert de référence d'équivalence jusqu'à la
  dernière PR, qui le retire.

## Conception

### Environnement

- Python **3.13**, comme les autres workflows steamicc (correction du 2026-11-30 : le noyau OCP 8.0.1.1.0 existe de 3.11 à 3.14 ; pas encore en 3.15). Ancienne note, fausse : le noyau OCP n'existerait pas pour le Python 3.14 du
  poste.
- build123d épinglé dans `support-photo/requirements.txt` (`build123d==0.13.0`
  et ses dépendances de test : pytest, numpy).
- Le README explique l'installation avec `uv venv --python 3.13` puis
  `uv pip install -r requirements.txt`.
- L'environnement local est `~/sandbox/venvs/build123d`, hors du dépôt.

### CI (demande de l'utilisateur, 2026-11-30)

- La CI de steami-tools **lance les tests du modèle build123d** et **met les
  dépendances en cache**. Un nouveau job installe Python 3.13 et les
  dépendances avec `uv`, puis lance `pytest support-photo/tests/modele`.
  - Le cache `uv` est indexé sur `support-photo/requirements.txt`, pour éviter
    de retélécharger les 900 Mo de build123d à chaque PR.
- Les tests OpenSCAD restants ne tournent pas en CI : ils demandent OpenSCAD
  2021.01 et une police précise, et disparaissent avec la PR 5. Les tests
  d'équivalence sont dans le même cas, puisqu'ils lisent les STL OpenSCAD
  versionnés.
- Le job s'appelle `modele`. Rendre son contexte obligatoire dans le ruleset
  de main est fait avec la session qui gère les rulesets (steamicc-26).

### Organisation du code (`support-photo/cad/`)

- `parametres.py` : toutes les cotes de `scad/parametres.scad`, avec les mêmes
  noms et les mêmes commentaires d'origine. Les grandeurs dérivées
  (`x_montant`, `logement`, `pions`, `reperes_y`…) sont calculées au même
  endroit.
- Les assertions (`assert` d'OpenSCAD) deviennent des fonctions de
  vérification qui lèvent une exception avec le même message.
- `carte.py` : contour de la carte, fonction `carte_point()`, repères (J8,
  Jacdac), `cuvette()`, `pince_j8()`, `jacdac_connecteurs()`.
  - Le contour vient de `scad/carte_contour.scad` tant qu'OpenSCAD est là,
    puis d'un `carte_contour.json` produit par `outils/gerber_contour.py`.
- Un fichier par pièce : `tete.py` (bras), `socle.py`, `support.py`,
  `poteau.py`, `cale.py`. Chacun fournit une fonction qui renvoie le solide
  dans le repère de la potence, comme les modules OpenSCAD.
- `potence.py` : assemblage, champ de la caméra, pièces « à plat » pour
  l'impression.
- `exporter.py` : écrit `stl/*.stl`, le nouveau dossier `step/*.step` et les
  plans `plans/*.svg`.
- `plans.py` : plans cotés, avec une petite fonction `cote(a, b, decalage,
  nom)` qui fixe le style (virgule, côté) et publie la valeur pour les tests.

### Paramètres modifiables

Les tests actuels changent un paramètre en ligne de commande
(`-D vis_longueur=10`). En build123d :

- les paramètres sont un objet (`dataclass`) avec ses valeurs par défaut ;
- chaque fonction de pièce reçoit cet objet ;
- un test crée une variante avec `replace(PARAMS, vis_longueur=10)`, et les
  grandeurs dérivées sont recalculées.

### Tests

- Chaque contrôle `controle_*` devient un test qui vérifie que le volume d'une
  intersection est nul, à une tolérance près (`< 1e-3 mm³`), ou qu'il ne
  l'est pas.
- Les tests d'assertion vérifient l'exception et son message.
- **Équivalence pendant la migration** : pour chaque pièce migrée, on compare
  au STL OpenSCAD de référence la boîte englobante (à 0,01 mm) et le volume (à
  0,01 %). Ces tests disparaissent avec OpenSCAD.
- Un test vérifie que les STL, STEP et SVG versionnés sont à jour, en
  comparant la géométrie, pas les octets, pour ne pas dépendre de la version
  du noyau.
  - Décision de l'étape 5 : les STL sont comparés **exactement**, triangle par
    triangle. Le maillage d'OCCT est déterministe pour une version du noyau,
    vérifié dans un conteneur Debian. Après une mise à jour du noyau, il faut
    régénérer les STL. Les STEP sont comparés par différence symétrique, et les
    plans par leurs cotes et l'empreinte de leurs coupes.
- Les tests de `test_xiaomi_ble.py` et `test_gerber_contour.py` ne changent
  pas.

### Découpage en PR

1. Environnement, paramètres, carte (`cuvette`) et **support V1c**, avec ses
   tests et son test d'équivalence.
2. **Socle** et **poteau** (logement, pions, repères, batterie, semelle),
   tests.
3. **Bras** et **cales**, champ de la caméra, assemblage, tests restants.
4. **Plans cotés** et export STEP.
5. Retrait d'OpenSCAD (`.scad`, `tests/openscad.py`, tests d'équivalence),
   README.

## Ce qui reste au constructeur

- Les noms internes des fonctions et des tests.
- La façon de réaliser chaque forme (offset, hull, slot…), tant que la pièce
  reste équivalente.
- La mise en page des plans, tant qu'ils donnent les mêmes cotes.
