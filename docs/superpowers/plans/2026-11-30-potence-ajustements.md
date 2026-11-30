# Potence photo : ajustements après le premier essai — plan de réalisation

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Recalculer la potence à partir des cotes mesurées de la tête, tourner la carte de 180° pour brancher la pince pogo sur J8, et ouvrir les ergots Jacdac.

**Architecture:** Toutes les cotes vivent dans `support-photo/scad/parametres.scad`. Le bras, le poteau et le socle s'en déduisent. Les ouvertures de la pince et de Jacdac s'ajoutent à `cuvette()` (`scad/carte.scad`), dans le repère du Gerber. Chaque ouverture a un contrôle `controle_*` dans `potence.scad` qui doit rendre vide.

**Tech Stack:** OpenSCAD 2021.01, pytest (rendus par la CLI OpenSCAD, `tests/openscad.py`).

**Spec:** `docs/superpowers/specs/2026-11-30-potence-ajustements-design.md`

## Global Constraints

- Les cotes viennent de la spec, sans arrondi.
- Chaque paramètre ajouté porte un commentaire en français qui donne son origine.
- `releves.md` donne la source et la date (2026-11-30) de chaque mesure.
- Pas de changement de `objectif_carte`, `marge_cale`, du champ ni de la cale (hors effet des cotes de la tête).
- `capteur_rotation = 0` doit continuer à se rendre (`test_rien_dans_le_champ_tourne`).
- Les tests se lancent depuis `support-photo/` : `python -m pytest -q tests` (environ 8 min). La sortie va dans un fichier, puis on en lit la fin.
- Commits en français, sans ligne d'attribution. Une PR vers `main` de `steamicc/steami-tools`, qui ferme les trois issues.

## Review Focus

1. **Vis de la patte** avec la cale de 5 mm et le lamage de 4,5 mm : son bout ne doit pas buter dans le montant. `controle_vis_patte` va jusqu'à 12 mm sous le bras, et le bout descend à environ 7,4 mm sans cale.
2. **Rainure de la pince** : elle ne doit pas couper le passage USB, la poche de batterie ni l'empreinte de la semelle. Elle doit sortir du socle du côté −X.
3. **Rainure Jacdac de J6** : elle est du côté du poteau, et doit s'arrêter avant l'empreinte de la semelle (x ≈ 64).
4. **Carte tournée** : le passage USB-C, les connecteurs Grove et le tunnel de batterie restent cohérents. Les contrôles existants doivent rester vides.
5. **`capteur_rotation = 0`** : `carte_rotation` vaut toujours 90 dans ce cas, et les ouvertures suivent le repère de la carte.

---

### Task 1 : Tête aux cotes mesurées

**Files:**
- Modify: `support-photo/scad/parametres.scad` (sections Tête, Patte)
- Modify: `support-photo/scad/tete.scad:7-10` (assertion de la vis)
- Modify: `support-photo/releves.md`
- Test: `support-photo/tests/test_gabarit.py`, `support-photo/tests/test_potence.py`

**Interfaces:**
- Produces : `patte_lamage` (profondeur du lamage de la patte, mm). Les autres noms de paramètres ne changent pas.

- [ ] **Step 1 : tests en rouge.** Dans `tests/test_gabarit.py` :
  - `PATTE_HAUTEUR_PLOT = 17.08 - 7.48` ;
  - `test_gabarit_couvre_la_tete` vérifie `xmin <= -(24.88 + 0.5)`, `xmax >= 118.3`, `ymin <= -(49.76 / 2 + 0.5)` et `ymax >= 49.76 / 2 + 0.5` ;
  - nouveau `test_logement_tete_aux_cotes_mesurees` : `ymax - ymin == approx(49.76 + 2 * (0.5 + 2.4), abs=0.05)` et `xmin == approx(-(24.88 + 0.5 + 2.4), abs=0.05)` ;
  - `test_assert_vis` : `vis_longueur=10`, `match="vis trop courte"` ;
  - nouveau `test_vis_de_14_suffit_grace_au_lamage` : `rendre("gabarit", vis_longueur=14)` ne lève rien.

  Dans `tests/test_potence.py` :
  - `Z_APPUI_TETE = 116 - 3 + 6.79` ;
  - `test_socle_pose_a_plat` attend `60 + 118.34 + 4`.

- [ ] **Step 2 :** `python -m pytest -q tests/test_gabarit.py tests/test_potence.py -k "gabarit or socle_pose or poteau_pose or vis_de_14" > /tmp/...` → attendu : ÉCHEC sur les cotes, la hauteur du plot et la vis de 14.

- [ ] **Step 3 : paramètres.**
  - Tête :
    - `tete_longueur = 100.06`, `tete_largeur = 49.76`, `tete_epaisseur = 17.08` ;
    - `tete_rayon = tete_largeur / 2`, `objectif_depuis_bout = tete_rayon` (choix : anneau concentrique au bout arrondi) ;
    - `anneau_diametre = 47.74`, `anneau_saillie = 23.87 - 17.08`.
  - Patte :
    - `patte_largeur = 16.39`, `patte_longueur = 40.76`, `patte_epaisseur = 7.48` ;
    - `patte_decalage = 0` (choix : patte centrée) ;
    - `patte_lamage = 4.5` ;
    - `trou_depuis_bout = 5.02 + trou_diametre / 2` ;
    - `fenetre_patte = 20.18`.
  - Assertion de `tete.scad` : `vis_longueur >= patte_epaisseur - patte_lamage + cale_epaisseur + ecrou_profondeur + ecrou_epaisseur + 1`.

- [ ] **Step 4 : `releves.md`.** Remplacer les lignes « Corps », « Épaisseur », « Objectif », « Anneau », « Patte », « Décalage », « Trou » et « Vis d'origine » par les mesures au pied à coulisse du 2026-11-30, en indiquant les deux choix faits sans mesure.

- [ ] **Step 5 :** `python -m pytest -q tests > /tmp/.../t1.log` puis lire la fin → attendu : tout passe.

- [ ] **Step 6 : commit.** `fix(support-photo): logement de la tête aux cotes mesurées au pied à coulisse`

### Task 2 : Carte tournée et rainure de la pince sur J8

**Files:**
- Modify: `support-photo/scad/carte.scad` (`carte_rotation`, `cuvette()`)
- Modify: `support-photo/scad/parametres.scad` (nouvelle section « Pince SWD sur J8 »)
- Modify: `support-photo/potence.scad` (pièce `controle_pince`, commentaire de `piece`)
- Modify: `support-photo/README.md` (section « Prise de vue »)
- Test: `support-photo/tests/test_potence.py`

**Interfaces:**
- Consumes : `pcb_epaisseur`, `z_creux`, `repere_carte()`.
- Produces : `j8_gerber`, `j8_angle`, `pince`, `pince_machoire`, `pince_bout`, `jeu_pince`, et le module `pince_j8()` (volume de la pince fermée, repère du Gerber, vers l'extérieur de la carte).

- [ ] **Step 1 : test en rouge.** `test_pince_sur_j8` : `assert est_vide("controle_pince")`.

- [ ] **Step 2 :** lancer ce test → attendu : ÉCHEC (« pièce inconnue »).

- [ ] **Step 3 : paramètres.**
  - `j8_gerber = [-22.57, -34.47]` et `j8_angle = 84` (pick and place de la V1c) ;
  - `pince = [60.63, 16.22, 21.19]` (longueur fermée, largeur, épaisseur fermée sur la carte) ;
  - `pince_machoire = 5.24` ;
  - `pince_bout = 3` (estimation : bout des mâchoires au-delà de J8, vers l'intérieur) ;
  - `jeu_pince = 1`.

- [ ] **Step 4 : `carte.scad`.**
  - `carte_rotation = capteur_rotation == 90 ? 0 : 90;` avec un commentaire : J8 à l'opposé du poteau, image retournée à la capture.
  - Module `pince_j8()` : dans le repère du Gerber, `translate(j8_gerber) rotate(j8_angle + 90)`, puis une boîte de `x = -pince_bout` à `pince[0] - pince_bout`, de largeur `pince[1]` centrée, de `z = -pcb_epaisseur - pince_machoire` à `+ pince[2]`.
  - Dans `cuvette()`, sous `repere_carte()` : rainure avec le même repère, de `x = -pince_bout - 3` à `x = 200`, de largeur `pince[1] + 2 * jeu_pince`, de `z = -z_creux` à `+1`.

- [ ] **Step 5 : `potence.scad`.** Ajouter `controle_pince`, l'intersection de `potence()` et de `repere_carte() pince_j8();`.

- [ ] **Step 6 : README, « Prise de vue ».**
  - Le filtre ffmpeg devient `-vf "select=gte(n\,60),hflip,vflip,format=yuvj420p"`.
  - Une phrase explique pourquoi : la carte est posée tournée pour que la pince SWD atteigne J8.

- [ ] **Step 7 :** `python -m pytest -q tests > …/t2.log` puis lire la fin → attendu : tout passe, `controle_usb`, `controle_grove` et `controle_champ` compris.

- [ ] **Step 8 : commit.** `feat(support-photo): carte tournée et rainure pour la pince SWD sur J8`

### Task 3 : Rainures Jacdac

**Files:**
- Modify: `support-photo/scad/parametres.scad` (section « Jacdac »)
- Modify: `support-photo/scad/carte.scad` (`cuvette()`, module `jacdac_connecteurs()`)
- Modify: `support-photo/potence.scad` (`controle_jacdac`)
- Test: `support-photo/tests/test_potence.py`

**Interfaces:**
- Consumes : `carte_bbox`, `pcb_epaisseur`, `repere_carte()`.
- Produces : `jacdac_gerber`, `jacdac` (`[longueur, largeur, épaisseur]`), `jacdac_recouvrement`, `jeu_jacdac`, et le module `jacdac_connecteurs()`.

- [ ] **Step 1 : test en rouge.** `test_connecteurs_jacdac` : `assert est_vide("controle_jacdac")`.

- [ ] **Step 2 :** lancer ce test → attendu : ÉCHEC (« pièce inconnue »).

- [ ] **Step 3 : paramètres.**
  - `jacdac_gerber = [[26.233, 0], [-26.2325, 0]]` (J6, J5) ;
  - `jacdac = [14.15, 9.53, 5.03]` ;
  - `jacdac_recouvrement = 4` (estimation : longueur du connecteur sur la carte) ;
  - `jeu_jacdac = 1`.

- [ ] **Step 4 : `carte.scad`.** Pour chaque ergot, avec `s = sign(p[0])` et `bord = s > 0 ? carte_bbox[1][0] : -carte_bbox[0][0]` :
  - **Connecteur** (`jacdac_connecteurs()`) : boîte de `|x| = bord - jacdac_recouvrement` sur `jacdac[0]` vers l'extérieur, de largeur `jacdac[1]` centrée sur `p[1]`, de `z = -pcb_epaisseur - jacdac[2]` à `+jacdac[2]`.
  - **Rainure** (dans `cuvette()`) : de `|x| = bord - 6` à `bord + 20`, de largeur `jacdac[1] + 2 * jeu_jacdac`, de `z = -(pcb_epaisseur + jacdac[2] + 1)` à `+1`.

- [ ] **Step 5 : `potence.scad`.** Ajouter `controle_jacdac`, l'intersection de `potence()` et de `repere_carte() jacdac_connecteurs();`.

- [ ] **Step 6 :** `python -m pytest -q tests > …/t3.log` puis lire la fin → attendu : tout passe.

- [ ] **Step 7 : commit.** `feat(support-photo): rainures pour brancher un câble Jacdac sur J5 et J6`

### Task 4 : STL, README et vérification finale

**Files:**
- Modify: `support-photo/stl/*.stl` (régénérés)
- Modify: `support-photo/README.md`

- [ ] **Step 1 : STL.** Régénérer chaque fichier avec la commande du README : `gabarit`, `gabarit-carte`, `socle`, `poteau`, `cale-1` à `cale-5`. Vérifier que chaque rendu passe sans ERROR ni WARNING.

- [ ] **Step 2 : README.**
  - Les trois pièces sont à réimprimer, à cause des cotes de la tête corrigées.
  - Nouvelle section « Flasher en SWD carte posée » : pince pogo sur J8, côté opposé au poteau, ST-Link.
  - Jacdac : câble branché sur J5 ou J6, relevé par la rainure.
  - La vis d'origine M5 × 12 suffit sans cale ; la M5 × 25 reste prévue pour la cale.

- [ ] **Step 3 :** `python -m pytest -q tests > …/t4.log` puis lire la fin → attendu : tout passe. Puis `ruff check support-photo` avec la version de `requirements` du dépôt, si elle existe.

- [ ] **Step 4 : commit.** `chore(support-photo): STL régénérés et README des ajustements`
