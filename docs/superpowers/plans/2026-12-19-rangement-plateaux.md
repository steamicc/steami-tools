# Plateaux de rangement — plan de réalisation

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Plateaux imprimés qui rangent les cartes V1c au pas de 13 mm, rangent les modules Jacdac, et vont directement sur le banc.

**Architecture:** Deux nouvelles pièces au gabarit du logement existant. `plateau_carte` réutilise `cuvette()` et l'ouvre par le dessous ; `plateau_jacdac` est une table percée sur une jupe. Les volumes de contrôle (carte, câbles, modules) servent aux tests de collision dans la pile.

**Tech Stack:** Python 3.13, build123d 0.13.0, pytest 9.2.0, ruff 0.17.6.

**Spec:** `docs/superpowers/specs/2026-12-19-rangement-plateaux-design.md`

## Global Constraints

- Le dessus du circuit, des plateaux et du socle est à z = 0. Les plateaux font 13 mm (`support_epaisseur`), qui est aussi le pas de la pile.
- Les STL, STEP et plans existants ne changent pas : `git diff --stat -- support-photo/stl support-photo/step support-photo/plans` ne montre que des ajouts.
- Aucun aimant, aucun acier, aucune pièce métallique dans les trous des modules.
- Toute cote est un champ de `Params`, commenté en français avec son origine.
- Toutes les pièces s'impriment sans support.
- Commits : `feat: …` ou `docs: …`, en français, minuscules, sans ligne d'attribution, avec « Refs #33 » dans le corps.
- Commandes depuis `support-photo/`, avec `PY=~/venvs/build123d/bin/python`.

## Review Focus

1. Plateau posé à l'envers (tourné de 180°) sur un autre : les pions doivent l'empêcher de s'asseoir. → tâche 2
2. Connecteur Jacdac moins enfoncé que les 4 mm estimés : le plateau reste utilisable sur le banc. → tâche 1
3. Fiche USB-C plus basse que le volume de contrôle (départ à z = −1,6) : elle passe quand même. → tâche 1
4. Module enfiché sur deux picots, câble branché, à côté d'un picot voisin : le connecteur ne touche rien. → tâche 3
5. Plateau Jacdac au-dessus d'une carte câblée : la jupe ne pince pas les câbles. → tâche 3

## Fichiers

| Fichier | Rôle |
|---|---|
| `cad/parametres.py` | nouvelles cotes, section « Plateaux de rangement » |
| `cad/carte.py` | + `carte_enveloppe` |
| `cad/support.py` | `trous_des_pions` inchangé, réutilisé |
| `cad/plateau.py` (nouveau) | plateau de carte, pions et trous de pile, éprouvette Jacdac |
| `cad/jacdac.py` (nouveau) | modules EC30, plateau Jacdac, picot, potelet, éprouvette des trous |
| `cad/exporter.py`, `cad/plans.py` | nouvelles pièces et nouveaux plans |
| `tests/modele/test_plateau.py`, `tests/modele/test_jacdac.py` (nouveaux) | contrôles |

---

### Task 1 : Plateau de carte, seul et sur le banc

**Files:** Modify `cad/parametres.py`, `cad/carte.py` ; Create `cad/plateau.py`, `tests/modele/test_plateau.py`

**Interfaces — Produces:**
- `carte.carte_enveloppe(p)` : circuit, plus `carte_dessus` au-dessus et `carte_sous` au-dessous en retrait de `rebord`. Au-delà de y Gerber < −54 (connecteur micro:bit), le circuit seul.
- `plateau.plateau_carte(p)`, en place ; `plateau.plateau_carte_a_plat(p)`, dessous à z = 0.
- `plateau.bossage_pion_1(p)` : bossage, sans son trou.
- `Params` :

```python
carte_dessus: float = 6  # écran (utilisateur, 2026-11-27) ; le D-PAD atteint 5 mm (STEP V1c)
carte_sous: float = 3.73  # connecteur de batterie J1, sous le circuit (STEP V1c)
plateau_rebord_epaisseur: float = 2.5  # rebord d'appui du circuit, ouvert par le dessous
plateau_usb_profondeur: float = 8.5  # rainure USB-C : la fiche peut partir de z = -1,6
plateau_usb_degagement: float = 1  # sous le plateau, au-dessus de la fiche de la carte du dessous
bossage_rayon: float = 4.6  # autour du trou du pion 1
bossage_retrait: float = 1  # dessous du bossage, au-dessus du circuit du dessous
jeu_traverse: float = 0.5  # entre le bout du connecteur Jacdac et la traverse
encoche_cable: tuple = (5, 3)  # profondeur dessus, dessous : il reste 5 mm de traverse
prise: tuple = (30, 10)  # encoches pour les doigts sur les côtés ±X : longueur, profondeur
prise_y: tuple = (50, 45)  # centres des encoches : côté -X, côté +X
etiquette: tuple = (30, 9, 0.4)  # creux pour l'étiquette, face +Y : largeur, hauteur, profondeur
etiquette_x: float = 20  # centre, à l'écart de la rainure USB-C
```

Construction : plaque du logement − `cuvette(replace(p, usb_profondeur=p.plateau_usb_profondeur))` − ouverture sous la carte − `batterie_tunnel` ; puis + bossage, + traverses Jacdac ; puis − encoches, − `trous_des_pions`, − dégagement USB-C, − prises, − étiquette.
- L'ouverture garde le rebord sur `plateau_rebord_epaisseur`, puis s'élargit jusqu'au contour + `jeu_carte` par paliers de 0,5 mm (pente de 45°, imprimable).
- Le logement du connecteur Jacdac traverse le plateau, du bord de la carte à `jacdac[0] - jacdac_recouvrement + jeu_traverse` au-delà.
- Les encoches du câble vont du logement du connecteur au bord du plateau, à la largeur de la rainure.

- [ ] **Step 1 : tests** (fixtures de module `le_plateau`, `le_socle`)

```python
def test_un_seul_morceau(le_plateau): assert len(le_plateau.solids()) == 1
def test_encombrement(le_plateau):
    b, s = le_plateau.bounding_box(), support.support_v1c(PARAMS).bounding_box()
    for axe in "XYZ":
        assert getattr(b.min, axe) == pytest.approx(getattr(s.min, axe), abs=1e-3)
        assert getattr(b.max, axe) == pytest.approx(getattr(s.max, axe), abs=1e-3)
def test_pose_et_cale_sur_le_socle(...):   # libre en place ; décalé de ±0,15 mm en X puis en Y, il touche
def test_carte_et_cables_libres(le_plateau):
    for v in (carte.carte_enveloppe(PARAMS), carte.pince_j8(PARAMS), carte.jacdac_connecteurs(PARAMS),
              carte.fiche_usb(PARAMS), Pos(0, 0, -1.6) * carte.fiche_usb(PARAMS), support.batterie_tunnel(PARAMS)):
        assert (le_plateau & v).volume < VIDE
def test_carte_appuyee(le_plateau):        # enveloppe de la carte baissée de 0,1 mm : touche le rebord (> 1 mm³)
def test_ouvert_sous_la_carte(le_plateau): # plaque du contour en retrait de rebord + 0,1, de z = -13 à -1,6, moins bossage_pion_1 : vide
def test_connecteur_moins_enfonce():       # jacdac_recouvrement = 3 pour le connecteur seulement : libre sur J5 ; plateau construit avec 3 : un seul morceau
```

- [ ] **Step 2 :** `$PY -m pytest -q tests/modele/test_plateau.py` → échec à l'import de `cad.plateau`
- [ ] **Step 3 :** implémenter
- [ ] **Step 4 :** même commande → tout passe ; `uvx ruff@0.17.6 check ..` propre
- [ ] **Step 5 :** commit `feat: ajouter le plateau de rangement d'une carte`

Le contrôle du tunnel porte sur la partie hors du bossage ; si les deux se touchent, réduire le bossage, pas le tunnel.

### Task 2 : Pile de plateaux et éprouvette Jacdac

**Files:** Modify `cad/parametres.py`, `cad/plateau.py`, `tests/modele/test_plateau.py`

**Interfaces — Produces:**
- `plateau.pions_de_pile(p)` (volumes au-dessus de z = 0) et `plateau.trous_de_pile(p)` (borgnes par le dessous). `plateau_carte` intègre les deux.
- `plateau.eprouvette_jacdac_a_plat(p)` : le plateau réduit à x > 15 et 0 < y < 30 (logement de J6, traverse et rebord).
- `Params` : `pions_pile: tuple = ((39, 70), (-55, -33))` (le premier dans un trou rond, le second dans une boutonnière selon X), `boutonniere_pile: float = 1`. Diamètre, hauteur et jeu : `pion` et `jeu_pion`.

- [ ] **Step 1 : tests**, avec `PAS = Pos(0, 0, PARAMS.support_epaisseur)` et `charge = carte_enveloppe + jacdac_connecteurs + fiche_usb`

```python
def test_pile_sans_collision(le_plateau):
    dessous, dessus = [le_plateau, charge], [PAS * le_plateau, PAS * charge]
    for a in dessous:
        for b in dessus:
            assert (a & b).volume < VIDE
def test_pile_calee(le_plateau):           # plateau du dessus décalé de ±0,15 mm en X puis en Y : touche un pion
def test_pile_a_l_envers_impossible(le_plateau):  # tourné de 180° autour du centre de son encombrement : collision > 1 mm³
def test_pions_de_pile_hors_de_la_carte():        # pions & charge : vide
def test_eprouvette_jacdac(le_plateau):    # un seul solide, incluse dans le plateau, connecteur J6 libre
```

`test_encombrement` (tâche 1) compare désormais le haut à `pion[1]`.

- [ ] **Step 2 :** lancer `test_plateau.py` → les nouveaux tests échouent
- [ ] **Step 3 :** implémenter
- [ ] **Step 4 :** lancer → tout passe. Si une position de pion gêne, la déplacer dans `pions_pile` ; ne pas réduire un jeu.
- [ ] **Step 5 :** commit `feat: empiler les plateaux de cartes`

### Task 3 : Plateau Jacdac, picots et potelets

**Files:** Modify `cad/parametres.py` ; Create `cad/jacdac.py`, `tests/modele/test_jacdac.py`

**Interfaces:**
- Consumes : `plateau.trous_de_pile(p)`, `support.trous_des_pions(p)`, `plateau.bossage_pion_1(p)`, `plateau.plateau_carte(p)`.
- Produces : `plateau_jacdac(p)` et `plateau_jacdac_a_plat(p)` (retourné, table sur le plateau d'impression) ; `picot_a_plat(p)` et `potelet_a_plat(p)` (debout, tige en bas, z = 0) ; `eprouvette_trous_a_plat(p)` ; `module(p, entraxe, colonne, rangee)` (enveloppe du module posé sur ses picots, connecteurs gauche et droit branchés en option `cables=True`) ; `trou(p, colonne, rangee) -> (x, y)`.
- Constantes : `MODULES = {"curseur": (5, 2), "bouton rotatif": (3, 2), "bouton carré": (3, 2), "lumière": (2, 2), "aimant": (2, 2), "anneau": (3, 3)}` et `RANGEMENT_KIT_A`, liste de `(nom, colonne, rangee)` qui suit le tableau de la spec.
- `Params` :

```python
grille: tuple = (10, 12)  # trous : colonnes, rangées
grille_pas: float = 10  # format EC30
grille_origine: tuple = (-53, -39.5)  # premier trou
table_epaisseur: float = 4
jupe: float = 3  # épaisseur ; côté -Y, 1,8 : la jupe passe à côté de la carte du dessous
jupe_moins_y: float = 1.8
picot_tige: tuple = (4, 3.8)  # diamètre, longueur : ne dépasse pas sous la table
jeu_tige: float = 0.05  # par côté ; à choisir avec l'éprouvette
picot_collerette: tuple = (5, 6)
picot_teton: tuple = (2.9, 3)  # trou EC30 de 3,1 mm
potelet: tuple = (6, 25, 9)  # diamètre, hauteur, diamètre de la tête, évasée à 45°
module_bord: tuple = (2.5, 1.5)  # EC30 : du trou au bord, puis dépassement du connecteur
```

Les bossages sous la table portent les trous du banc et de la pile. La jupe est ouverte devant J5 et J6, sur la largeur de la rainure et jusqu'à 6 mm au-dessus du circuit du dessous. L'éprouvette des trous est une plaque de 4 mm avec cinq trous (jeu par côté : 0 ; 0,05 ; 0,1 ; 0,15 ; 0,2), repérés par 1 à 5 encoches, plus un pion de pile et un trou de pion.

- [ ] **Step 1 : tests**

```python
def test_un_seul_morceau(...): ...          # plateau, picot, potelet, éprouvette : un solide chacun
def test_sur_le_socle(...): ...             # libre en place, calé à ±0,15 mm ; rien au-dessus de z = 0
def test_au_dessus_d_un_plateau_charge(...):  # PAS * plateau_jacdac & (plateau_carte, charge) : vide
def test_grille_traversante(table):         # les 120 trous : cylindre Ø 4 de z = -4 à 0 libre
def test_picot_dans_l_ec30():               # téton < 3,1 ; collerette <= 5 ; tige <= table_epaisseur
def test_connecteur_au_dessus_de_la_table(table):  # module 2 × 2 avec câbles, sur ses picots : libre, et libre du picot d'un module voisin placé à 2 colonnes
def test_rangement_kit_a():                 # modules sans câbles deux à deux disjoints, trous dans la grille, rangées 11 et 12 libres, 7 modules
```

Le module voisin de `test_connecteur_au_dessus_de_la_table` se place là où le câble sort entre deux rangées de picots ; l'enveloppe du connecteur est celle de `carte.jacdac_connecteurs` (5,03 mm de part et d'autre du circuit).

- [ ] **Step 2 :** `$PY -m pytest -q tests/modele/test_jacdac.py` → échec à l'import
- [ ] **Step 3 :** implémenter
- [ ] **Step 4 :** lancer → tout passe ; ruff propre
- [ ] **Step 5 :** commit `feat: ajouter le plateau jacdac et ses picots`

### Task 4 : Livrables, plans cotés et README

**Files:** Modify `cad/exporter.py`, `cad/plans.py`, `tests/modele/test_livrables.py`, `README.md`, `releves.md` ; Create les fichiers de `stl/`, `step/`, `plans/`

**Interfaces — Produces:** pièces `plateau-carte`, `plateau-jacdac`, `picot`, `potelet`, `eprouvette-jacdac`, `eprouvette-trous` ; plans `plateau-carte` et `plateau-jacdac`.

- [ ] **Step 1 : cotes attendues**, ajoutées à `test_cotes`

```python
("plateau-carte", "plateau_epaisseur", 13), ("plateau-carte", "pion_pile", 4), ("plateau-carte", "traverse", 2.6),
("plateau-carte", "rebord_epaisseur", 2.5), ("plateau-jacdac", "grille_pas", 10),
("plateau-jacdac", "table_epaisseur", 4), ("plateau-jacdac", "hauteur", 13),
```

`traverse` vaut 43,8 − (30,53 + 10,15 + 0,5) ; tolérance de ce cas : 0,05.

- [ ] **Step 2 :** `$PY -m pytest -q tests/modele/test_livrables.py` → les nouveaux cas échouent
- [ ] **Step 3 :** ajouter les pièces et les plans, puis `$PY -m cad.exporter`. Ouvrir chaque nouveau SVG en image et corriger les cotes qui se chevauchent.
- [ ] **Step 4 :** README : section « Rangement » (pièces, impression, usage sur la pile et sur le banc, ordre des essais de la spec, interdiction du métal dans les trous des modules). `releves.md` : hauteurs tirées du STEP et format EC30, avec leurs sources.
- [ ] **Step 5 :** suite complète `$PY -m pytest -q tests` (environ 4 min) et ruff → tout passe ; aucun fichier existant modifié dans `stl/`, `step/`, `plans/`
- [ ] **Step 6 :** rendre une image de la pile (deux plateaux chargés et le plateau Jacdac) et la regarder
- [ ] **Step 7 :** commit `feat: publier les plateaux de rangement`, push, PR vers `main` avec « Refs steamicc/steami-tools#33 » : l'issue reste ouverte pour les essais sur pièce
