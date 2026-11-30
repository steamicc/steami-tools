# Support de carte interchangeable — plan de réalisation

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Socle commun avec un logement et deux pions, support V1c « banc » amovible qui reprend la cuvette actuelle, et repères fixes dans la bande du bas.

**Architecture:**
- `socle()` ne contient plus la cuvette. Il porte :
  - le logement ouvert côtés −X et +Y ;
  - les pions ;
  - les creux des repères ;
  - la poche de batterie et la fin du tunnel.
- Un nouveau module `support_v1c()` est la plaque du logement, moins `cuvette()`, moins le tunnel, moins le trou rond et la boutonnière.
- `potence()` assemble socle, support, poteau et bras. Les contrôles de la carte (USB, Grove, pince, Jacdac, champ) portent sur l'assemblage.

**Tech Stack:** OpenSCAD 2021.01, pytest.

**Spec:** `docs/superpowers/specs/2026-11-30-support-interchangeable-design.md`

## Global Constraints

- Le dessus du circuit reste à z = 0, comme `objectif_carte`. Le dessus du socle et le dessus du support sont à z = 0.
- `socle_epaisseur = 16`, support de 13 mm, fond du socle de 3 mm sous le logement.
- Aucun aimant ni pièce métallique ajoutée.
- Le poteau ne doit pas changer : comparer ses facettes avant et après.
- Paramètres commentés en français avec leur origine. Commits avec « Refs #<issue> », sans ligne d'attribution.
- Tests depuis `support-photo/` : `python3 -m pytest -q tests`, sortie dans un fichier, dont on lit la fin.

## Review Focus

1. Le tunnel de batterie doit être continu entre le support (x de 10 à 43,8) et le socle (x de 44 à 58), à la même hauteur.
2. Les pions et leurs trous : le pion 1 dans le trou rond, le pion 2 dans la boutonnière allongée selon X. Ils restent hors du tunnel.
3. Les rainures de la pince et de Jacdac J5 débouchent côté −X. L'USB-C débouche côté +Y. Celle de Jacdac J6 s'arrête au bord du support.
4. Les repères sont dans l'image réelle (cale de 3 mm) et hors du logement.
5. Le poteau ne change pas, et les vis du pied restent assez longues avec un socle de 16 mm.

---

### Task 1 : Socle commun, support V1c et pions

**Files:**
- Modify :
  - `support-photo/scad/parametres.scad` (section « Support interchangeable », `socle_epaisseur = 16`) ;
  - `support-photo/scad/potence_corps.scad` (`socle()`, `potence()`, nouveaux modules) ;
  - `support-photo/potence.scad` (pièce `support_v1c`, contrôles) ;
  - les tests.

**Interfaces — Produces :**
- `logement` = `[[x_min, y_min], [x_max, y_max]]`, avec :
  - `x_min = -socle_xy[0] / 2 - 1` (ouvert) ;
  - `x_max = 44` ;
  - `y_min` = bas de la cuvette (`carte_point` du coin micro:bit, moins `jeu_carte`), moins 2 ;
  - `y_max = socle_xy[1] / 2 + 1` (ouvert).
- `support_epaisseur = 13`, `jeu_support = 0.2`.
- `pions = [[5, y], [-50, y]]` avec `y = logement[0][1] + 2.5`, `pion = [4, 3]` (diamètre, hauteur), `jeu_pion = 0.2`.
- Les modules `support_v1c()` et `logement_2d()`.

- [ ] **Tests en rouge**, dans `test_potence.py` :
  - `test_support_pose_dans_le_logement` : `controle_support` est vide (intersection du socle et du support) ;
  - `test_support_cale`, paramétré par décalage `[±0.3, 0]` et `[0, ±0.3]` :
    - `controle_jeu_support` n'est pas vide ;
    - ce contrôle est le support décalé de `decalage_controle` contre socle et pions ;
    - −X et +Y sont ouverts, mais le décalage fait toucher un pion ;
  - `test_support_pose_a_plat` : boîte de 13 mm de haut ;
  - `test_socle_pose_a_plat` : 16 mm de haut ;
  - `test_poteau_inchange` : les facettes de `poteau` sont égales à celles de `stl/poteau.stl` sur main ;
  - `test_fil_de_batterie_passe` : `controle_tunnel` est vide, où `controle_tunnel` est l'intersection du tunnel et de socle ∪ support.
- [ ] Lancer les tests et vérifier qu'ils échouent.
- [ ] **Implémenter :**
  - **socle** : bloc, moins le logement (de z = −13 à +1), moins la poche de batterie, moins le tunnel, moins l'empreinte et les vis, plus les pions (de z = −13 à −13 + 3) ;
  - **support** : `linear_extrude` de `offset(delta = -jeu_support)` du logement ramené au socle, de z = −13 à 0, moins `cuvette()`, moins le tunnel, moins le trou rond (Ø 4 + 2 × 0,2) et moins la boutonnière (même largeur, ±2 mm selon X), tous deux de 3,2 mm de profondeur.
- [ ] Les contrôles `controle_usb`, `controle_grove`, `controle_pince` et `controle_jacdac` portent sur `potence()`, qui contient le support.
- [ ] Suite complète, puis commit.

### Task 2 : Repères fixes

**Files:** `parametres.scad`, `potence_corps.scad`, tests.

**Interfaces — Produces :**
- `image_reelle` = `champ_ref * (z_objectif + 3) / champ_ref_distance`, avec la cale nominale et sans marge ;
- `boussole = 20`, `niveau = [32, 7]`, `reperes_y` (milieu de la bande du bas), `jeu_repere = 0.15`, `repere_profondeur = 2`.

- [ ] **Tests en rouge :**
  - `test_reperes_dans_l_image` : rendre `socle` avec `boussole=30` lève « repère hors de l'image » ;
  - `test_reperes_hors_du_logement` : rendre `socle` avec `boussole=24` lève une assertion ;
  - `test_creux_des_reperes` : `controle_reperes` (objets nominaux posés dans leurs creux, intersectés avec le socle) est vide.
- [ ] Assertions et creux, centrés :
  - boussole en (41, `reperes_y`) ;
  - niveau en (−25, `reperes_y`), couché selon X.
- [ ] Suite complète, puis commit.

### Task 3 : Plans, STL et README

- [ ] `plans.scad` :
  - plan `socle` : logement (longueur, largeur), pions (entraxe, Ø), creux des repères, épaisseur de 16 ;
  - nouveau plan `support` : la vue de dessus de cuvette et de rainures de l'ancien plan du socle, plus le trou rond et la boutonnière.
  - `outils/plans.py` ajoute `support` à `PLANS`.
  - Tests de `test_plans.py` mis à jour (cotes du support et du socle) ; ils doivent passer en rouge avant la modification.
- [ ] Régénérer les STL : `socle`, `support-v1c` (nouveau), `gabarit-carte`. Le poteau et le bras sont inchangés : vérifier leurs facettes.
- [ ] Régénérer les plans (`python3 outils/plans.py`).
- [ ] README :
  - les pièces, avec le support interchangeable posé sur ses pions ;
  - la commande d'impression ;
  - le montage ;
  - les repères ;
  - le poteau à ne pas réimprimer.
- [ ] Suite complète, puis commit.
