# Potence photo : plans cotés — plan de réalisation

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Produire un plan SVG coté par pièce (bras, socle, poteau), généré à partir des paramètres de la potence.

**Architecture:**
- `scad/cotes.scad` contient le module de cotation.
- `plans.scad` place les vues (`projection()`) et les cotes.
- `outils/plans.py` rend chaque plan en SVG et le met en noir sur fond blanc.
- Les tests lisent les `ECHO: "COTE …"`.

**Tech Stack:** OpenSCAD 2021.01, Python 3, pytest.

**Spec:** `docs/superpowers/specs/2026-11-30-potence-plans-cotes-design.md`

## Global Constraints

- Valeurs affichées en mm, au centième près, avec une virgule (« 50,76 »).
- Tout le texte est en français et en Liberation Sans, installée et présente avec OpenSCAD.
- Aucune cote n'est écrite en dur : chacune est calculée à partir des paramètres ou des modules existants.
- Tests à lancer depuis `support-photo/` (`python3 -m pytest -q tests`). La sortie va dans un fichier, dont on lit la fin.
- Commits en français, sans ligne d'attribution, avec « Refs #<issue> ».

## Review Focus

1. Cote d'une rainure tournée (J8 à 174°) : elle doit mesurer la largeur perpendiculaire à la rainure, pas sa projection sur X.
2. Texte qui chevauche une vue ou une autre cote : à vérifier à l'œil sur les SVG.
3. SVG lisibles sur le thème sombre de GitHub : fond blanc obligatoire.
4. La comparaison « SVG à jour » doit être stable d'un rendu à l'autre. Sinon, la remplacer par la comparaison des cotes.

---

### Task 1 : Module de cotation et point d'entrée

**Files:**
- Create: `support-photo/scad/cotes.scad`, `support-photo/plans.scad`, `support-photo/tests/test_plans.py`
- Modify: `support-photo/tests/openscad.py` (fonction `rendre_plan`)

**Interfaces:**
- Produces :
  - `cote(a, b, decalage, nom)` ;
  - `cote_diametre(centre, d, angle, nom)` ;
  - `contour(e = 0.3)` ;
  - `function texte_cote(v)` → chaîne avec virgule ;
  - `rendre_plan(plan) -> (Path, cotes: dict[str, float])`.

- [ ] Test en rouge : `test_texte_cote` rend `plans.scad` avec `plan="essai"` et vérifie que les ECHO donnent `COTE essai = 12.35` et le texte « 12,35 ».
- [ ] Implémenter, lancer le test → il passe. Commit.

### Task 2 : Plan du bras

**Files:** `support-photo/plans.scad`, `support-photo/tests/test_plans.py`

- [ ] Tests en rouge :
  - `rendre_plan("bras")` n'est pas vide ;
  - `logement_largeur == approx(49.76 + 1)` ;
  - `ouverture_anneau == approx(47.74 + 3)` ;
  - `jonction_entraxe == approx(30)` ;
  - `plot_hauteur == approx(17.08 - 7.48)`.
- [ ] Vue de dessus (silhouette) et coupe en long ; cotes de la spec. Commit.

### Task 3 : Plans du socle et du poteau

**Files:** `support-photo/plans.scad`, `support-photo/tests/test_plans.py`

- [ ] Tests en rouge :
  - `rainure_j8 == approx(16.22 + 2)` ;
  - `rainure_jacdac == approx(9.53 + 2)` ;
  - `creux == approx(11)` ;
  - `semelle_largeur == approx(44)` ;
  - le plan du poteau n'est pas vide.
- [ ] Vues et cotes de la spec. Commit.

### Task 4 : Génération, SVG versionnés, README

**Files:**
- Create: `support-photo/outils/plans.py`, `support-photo/plans/{bras,socle,poteau}.svg`
- Modify: `support-photo/README.md`, `support-photo/tests/test_plans.py`

- [ ] Test en rouge : `test_svg_a_jour` régénère chaque plan dans un dossier temporaire et compare au SVG versionné.
- [ ] `outils/plans.py` :
  - rendre chaque plan ;
  - remplacer le style `stroke="black" fill="lightgray" stroke-width="0.5"` par `fill="black" stroke="none"` ;
  - ajouter un `<rect>` blanc en fond.
- [ ] Générer, regarder chaque SVG (conversion en PNG pour les voir), corriger la mise en page.
- [ ] README : section « Plans cotés », avec liens vers les trois SVG et la commande de génération.
- [ ] Suite complète. Commit.
