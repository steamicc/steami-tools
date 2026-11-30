# Migration build123d, PR 1 : paramètres, carte et support V1c — plan de réalisation

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Porter en build123d les paramètres, la carte (cuvette, pince, Jacdac) et le support V1c. Les nouvelles pièces doivent être équivalentes aux STL OpenSCAD versionnés.

**Architecture :**
- `support-photo/cad/parametres.py` : une `dataclass` gelée `Params`, avec les valeurs de base et les grandeurs dérivées en propriétés, et un objet `PARAMS` par défaut.
- `cad/carte.py` et `cad/support.py` prennent un `Params`.
- Les tests sont sous `tests/modele/`. Ils sont ignorés si build123d manque (`pytest.importorskip`), pour que la suite OpenSCAD tourne encore sous le Python 3.14 du poste.

**Tech Stack :** Python 3.12, build123d 0.13.0, pytest, numpy.

**Spec :** `docs/superpowers/specs/2026-11-30-potence-build123d-design.md`

## Global Constraints

- Les valeurs et les commentaires d'origine viennent de `scad/parametres.scad`, sans changement. Aucune forme ne change.
- Les fichiers OpenSCAD ne sont pas modifiés.
- Équivalence avec le STL OpenSCAD de référence : boîte englobante à 0,01 mm près, volume à 0,01 % près.
- Commande de test : `~/sandbox/venvs/build123d/bin/python -m pytest -q tests`. Elle lance toute la suite, OpenSCAD comprise. La sortie va dans un fichier, dont on lit la fin.
- Ruff 0.17.6 avec le `ruff.toml` du dépôt : le check exigé.

## Review Focus

1. Grandeurs dérivées : même valeur qu'OpenSCAD pour `logement`, `pions`, `socle_xy` et `carte_centre`. Le test les compare à des valeurs lues dans un rendu OpenSCAD.
2. Offsets 2D : `offset(r)` d'OpenSCAD (arrondi) contre `offset(kind=Kind.ARC)`.
3. Variantes de paramètres : `replace(PARAMS, …)` recalcule bien les dérivées.
4. Python 3.14 sans build123d : les tests CAO sont ignorés, pas en erreur.

---

### Task 1 : environnement, paramètres et contour de la carte

**Files :** `support-photo/requirements.txt`, `cad/__init__.py`, `cad/parametres.py`, `cad/contour.py`, `tests/cad/test_parametres.py`.

- [ ] `requirements.txt` : `build123d==0.13.0`, `pytest`, `numpy`, `pillow`.
- [ ] Tests en rouge :
  - `test_derivees` : `PARAMS.logement == ((-61, -48.16), (44, 80))` à 0,01 près, `pions` == `((5, -45.66), (-50, -45.66))`, `socle_xy == (120, 158)`, `carte_centre == (-0.01, -15.2119)` ;
  - `test_variante` : `replace(PARAMS, socle_epaisseur=20).z_tete_vis_pied == -14`.
- [ ] Implémenter `Params` et `contour.py`, qui lit `carte_bbox` et `carte_contour` dans `scad/carte_contour.scad`.
- [ ] Tests verts. Commit.

### Task 2 : carte et support V1c

**Files :** `cad/formes.py` (boîte, cylindre, plaque), `cad/carte.py`, `cad/support.py`, `tests/modele/test_support.py`, `.github/workflows/ci.yml` (job `modele`).

- [ ] Tests en rouge :
  - `test_support_equivalent` : boîte et volume de `support_a_plat()` égaux à ceux de `stl/support-v1c.stl` ;
  - `test_gabarit_carte_equivalent` : même chose avec `stl/gabarit-carte.stl` ;
  - `test_pince_ne_touche_pas_le_support` : volume de `support & pince_j8` < 1e-3 ;
  - `test_jacdac_ne_touche_pas_le_support` ;
  - `test_place_usb` : la fiche USB (boîte de `controle_usb`) ne touche pas le support ;
  - `test_place_grove`.
- [ ] Implémenter `cuvette(p)`, `pince_j8(p)`, `jacdac_connecteurs(p)`, `support_v1c(p)`, `gabarit_carte(p)` et les versions « à plat ».
- [ ] Job CI `modele` : Python 3.12, `astral-sh/setup-uv` avec cache indexé sur `support-photo/requirements.txt`, `uv pip install -r`, puis `pytest -q support-photo/tests/modele`.
- [ ] Tests verts, suite complète, ruff. Commit, PR. Prévenir steamicc-26 et Unification CI du nouveau job.
