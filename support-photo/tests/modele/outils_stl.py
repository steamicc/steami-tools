"""Lecture des STL pour les tests du modèle."""

from pathlib import Path

import numpy as np

VIDE = 1e-3  # mm³ : en dessous, une intersection est considérée comme vide


def triangles(chemin):
    """Triangles d'un STL ASCII ou binaire, tableau (n, 3, 3)."""
    donnees = Path(chemin).read_bytes()
    if donnees[:5] == b"solid" and b"facet" in donnees[:400]:
        sommets = [
            [float(v) for v in ligne.split()[1:4]]
            for ligne in donnees.decode().splitlines()
            if ligne.strip().startswith("vertex")
        ]
        return np.array(sommets).reshape(-1, 3, 3)
    n = int(np.frombuffer(donnees[80:84], "<u4")[0])
    type_facette = np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
    return np.frombuffer(donnees[84 : 84 + 50 * n], dtype=type_facette)["v"].astype(float)


def triangles_tries(chemin):
    """Triangles triés : deux exports du même solide donnent le même tableau, quel que soit l'ordre.

    La comparaison est exacte : le maillage d'OCCT est déterministe pour une version donnée du noyau
    (épinglée dans requirements.txt). Après une mise à jour du noyau, régénérer les STL.
    """
    t = triangles(chemin)
    return np.sort(t.reshape(len(t), 9).copy().view([("", float)] * 9), axis=0)
