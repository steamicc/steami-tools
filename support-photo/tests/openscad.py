"""Aides de test : rendu OpenSCAD en ligne de commande et lecture des STL."""

import subprocess
import tempfile
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
POTENCE = RACINE / "potence.scad"


class ErreurOpenSCAD(Exception):
    pass


def _valeur(v):
    if isinstance(v, str):
        return f'"{v}"'
    if isinstance(v, bool):
        return "true" if v else "false"
    return str(v)


def _lancer(piece, params):
    sortie = Path(tempfile.mkdtemp(prefix="potence-")) / f"{piece}.stl"
    commande = ["openscad", "-o", str(sortie), "-D", f'piece="{piece}"']
    for cle, valeur in params.items():
        commande += ["-D", f"{cle}={_valeur(valeur)}"]
    commande.append(str(POTENCE))
    resultat = subprocess.run(commande, capture_output=True, text=True)
    return resultat, sortie


MOTS_ERREUR = ("ERROR", "Assertion", "unknown", "undefined", "Ignoring")


def _verifier(resultat):
    """Toute erreur ou tout avertissement de nom inconnu fait échouer le rendu."""
    if resultat.returncode != 0 or any(m in resultat.stderr for m in MOTS_ERREUR):
        raise ErreurOpenSCAD(resultat.stderr)


def rendre(piece, **params):
    """Rend une pièce en STL et renvoie son chemin ; lève ErreurOpenSCAD en cas d'échec."""
    resultat, sortie = _lancer(piece, params)
    _verifier(resultat)
    if not sortie.exists():
        raise ErreurOpenSCAD("aucun STL produit :\n" + resultat.stderr)
    return sortie


def est_vide(piece, **params):
    """Vrai si OpenSCAD ne produit aucune géométrie pour cette pièce."""
    resultat, sortie = _lancer(piece, params)
    if any(m in resultat.stderr for m in MOTS_ERREUR):
        raise ErreurOpenSCAD(resultat.stderr)
    if "Current top level object is empty" in resultat.stderr:
        return True
    if resultat.returncode != 0:
        raise ErreurOpenSCAD(resultat.stderr)
    return bbox_ou_rien(sortie) is None


def bbox_ou_rien(stl):
    sommets = [
        tuple(float(v) for v in ligne.split()[1:4])
        for ligne in Path(stl).read_text().splitlines()
        if ligne.strip().startswith("vertex")
    ]
    if not sommets:
        return None
    return (
        tuple(min(s[i] for s in sommets) for i in range(3)),
        tuple(max(s[i] for s in sommets) for i in range(3)),
    )


def bbox(stl):
    """Boîte englobante ((xmin, ymin, zmin), (xmax, ymax, zmax)) d'un STL ASCII."""
    boite = bbox_ou_rien(stl)
    if boite is None:
        raise ErreurOpenSCAD(f"STL vide : {stl}")
    return boite


def facettes(stl):
    """Facettes d'un STL ASCII, triées : deux rendus du même solide donnent la même liste."""
    sommets = [ligne.split()[1:4] for ligne in Path(stl).read_text().splitlines() if ligne.strip().startswith("vertex")]
    return sorted(tuple(tuple(s) for s in sommets[i : i + 3]) for i in range(0, len(sommets), 3))


PLANS = RACINE / "plans.scad"


def rendre_plan(plan, **params):
    """Rend un plan coté en SVG ; renvoie (chemin, cotes) où cotes = {nom: (valeur, texte)}."""
    sortie = Path(tempfile.mkdtemp(prefix="potence-plan-")) / f"{plan}.svg"
    commande = ["openscad", "-o", str(sortie), "-D", f'plan="{plan}"']
    for cle, valeur in params.items():
        commande += ["-D", f"{cle}={_valeur(valeur)}"]
    commande.append(str(PLANS))
    resultat = subprocess.run(commande, capture_output=True, text=True)
    _verifier(resultat)
    if not sortie.exists():
        raise ErreurOpenSCAD("aucun SVG produit :\n" + resultat.stderr)
    cotes = {}
    for ligne in resultat.stderr.splitlines():
        # ECHO: "COTE nom = 12.35 | 12,35"
        if ligne.startswith('ECHO: "COTE '):
            corps = ligne[len('ECHO: "COTE ') : -1]
            nom, reste = corps.split(" = ", 1)
            valeur, texte = reste.split(" | ", 1)
            cotes[nom] = (float(valeur), texte)
    return sortie, cotes
