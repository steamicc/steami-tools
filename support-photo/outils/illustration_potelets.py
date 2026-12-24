#!/usr/bin/env python3
"""Illustration du README : deux potelets plantés dans la table Jacdac, câble enroulé, et vue de côté.

Usage, depuis support-photo/ (sans build123d : lit les STL versionnés) :
    uv run --no-project --with matplotlib --with numpy --with pillow python outils/illustration_potelets.py

La table et les potelets viennent des STL ; le câble est dessiné à la main. Produit images/potelets.webp.
"""

import io
import sys
from pathlib import Path

import matplotlib
import numpy as np
from PIL import Image

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Polygon, Rectangle  # noqa: E402
from mpl_toolkits.mplot3d.art3d import Line3DCollection, Poly3DCollection  # noqa: E402

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE))
sys.path.insert(0, str(RACINE / "tests" / "modele"))
from cad.parametres import PARAMS as P  # noqa: E402
from outils_stl import triangles  # noqa: E402

POTELETS = [(2, 10), (7, 10)]  # colonne, rangée : avant-dernière rangée
CABLE = "#202020"
LUMIERE = np.array([0.35, -0.45, 0.82])


def trou(colonne, rangee):
    """Centre d'un trou de la grille (comme cad.jacdac.trou, sans build123d)."""
    return P.grille_origine[0] + colonne * P.grille_pas, P.grille_origine[1] + rangee * P.grille_pas


def table():
    """Dessus de la table : le STL est retourné (table sur le plateau d'impression)."""
    t = triangles(RACINE / "stl" / "plateau-jacdac.stl") * np.array([1, -1, -1])
    return t[t[:, :, 2].max(axis=1) > -0.5]


def potelet(colonne, rangee):
    """Potelet planté : le STL est couché, (x, y, z) -> (-z, y, x + méplat)."""
    t = triangles(RACINE / "stl" / "potelet.stl")
    debout = np.stack([t[..., 2] - P.picot_meplat, t[..., 1], -t[..., 0]], axis=-1)
    x, y = trou(colonne, rangee)
    debout = debout + np.array([x, y, -P.picot_tige[1]])
    return debout[debout[:, :, 2].min(axis=1) > -0.01]


def couleurs(t, base):
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12
    k = 0.45 + 0.55 * np.clip(n @ LUMIERE, 0, 1)
    return np.clip(np.array(base)[None, :] * k[:, None], 0, 1)


def spire(xa, xb, y0, r, z0, z1, n=400):
    """Un tour de câble autour des deux potelets (piste de stade), en montant de z0 à z1."""
    droite = xb - xa
    tour = 2 * droite + 2 * np.pi * r
    points = []
    for d in np.linspace(0, tour, n):
        if d < droite:
            points.append((xa + d, y0 - r))
        elif d < droite + np.pi * r:
            a = (d - droite) / r - np.pi / 2
            points.append((xb + r * np.cos(a), y0 + r * np.sin(a)))
        elif d < 2 * droite + np.pi * r:
            points.append((xb - (d - droite - np.pi * r), y0 + r))
        else:
            a = (d - 2 * droite - np.pi * r) / r + np.pi / 2
            points.append((xa + r * np.cos(a), y0 + r * np.sin(a)))
    return np.column_stack([np.array(points), np.linspace(z0, z1, n)])


def vue_3d(ax):
    t = table()
    ax.add_collection3d(Poly3DCollection(t, facecolors=couleurs(t, (0.98, 0.84, 0.72)), edgecolor="none", zorder=1))
    (xa, y0), (xb, _) = (trou(*c) for c in POTELETS)
    r = P.potelet[0] / 2 + 0.9
    avant = []
    for i in range(4):  # moitié arrière des spires, puis potelets, puis moitié avant
        s = spire(xa, xb, y0, r, 7 + 3 * i, 10 + 3 * i)
        segments = np.stack([s[:-1], s[1:]], axis=1)
        arriere = segments[:, 0, 1] > y0
        ax.add_collection3d(Line3DCollection(segments[arriere], colors=CABLE, linewidths=5, zorder=2))
        avant.append(segments[~arriere])
    for c in POTELETS:
        t = potelet(*c)
        ax.add_collection3d(Poly3DCollection(t, facecolors=couleurs(t, (0.25, 0.45, 0.95)), edgecolor="none", zorder=3))
    for segments in avant:
        ax.add_collection3d(Line3DCollection(segments, colors=CABLE, linewidths=5, zorder=4))
    bout = np.array([[xa - r, y0, 7], [xa - r - 8, y0 + 4, 3], [xa - r - 14, y0 + 10, 0.5]])
    ax.plot(*bout.T, color=CABLE, lw=5, zorder=4)
    ax.set_xlim(-58, 52)
    ax.set_ylim(-20, 90)
    ax.set_zlim(-30, 80)
    ax.set_box_aspect((110, 110, 110))
    ax.view_init(28, -62)
    ax.set_axis_off()
    ax.set_title("Deux potelets dans les dernières rangées, câble enroulé autour", fontsize=13)
    ax.text(xb + 6, y0 + 4, 30, "tête Ø 9 :\nle câble\nne glisse pas", fontsize=10, zorder=10)
    ax.text(10, -25, 0, "table : modules du kit A\nsur les dix premières rangées", fontsize=10, zorder=10)


def vue_de_cote(b):
    """Coupe schématique d'un potelet planté, aux cotes des paramètres."""
    b.set_aspect("equal")
    b.axis("off")
    t, (_, ht), k = P.table_epaisseur, P.picot_tige, P.chanfrein_tige
    rt = P.picot_tige[0] / 2 + P.jeu_tige + P.serrage_tige
    rc, (d, h, tete) = P.picot_collerette[0] / 2, P.potelet
    evase = (tete - d) / 2
    largeur, entame = P.picot_fente
    b.add_patch(Rectangle((-14, -t), 28, t, fc="#f6d6b8", ec="k"))
    b.add_patch(Rectangle((-rt, -t - 0.01), 2 * rt, t + 0.02, fc="white", ec="none"))
    profil = [(rt - k, -ht), (rt, -ht + k), (rt, 0), (rc, 0), (d / 2, d / 2 - rc), (d / 2, h - evase - 1),
              (tete / 2, h - 1), (tete / 2, h), (0, h)]
    b.add_patch(Polygon([(-x, y) for x, y in reversed(profil)] + profil, fc="#4a74e8", ec="k"))
    b.add_patch(Rectangle((-largeur / 2, -ht), largeur, ht + entame, fc="white", ec="k", lw=0.6))
    for i in range(4):  # coupes du câble enroulé
        for x in (-d / 2 - 1.5, d / 2):
            b.add_patch(Rectangle((x, 3.5 + 3.4 * i), 1.5, 3.2, fc=CABLE, ec="none"))
    style = dict(fontsize=10, va="center", arrowprops=dict(arrowstyle="->"))
    b.annotate("tige fendue, enfoncée à la main :\nses deux moitiés se resserrent\net tiennent dans le trou",
               (0.3, -2), (9, -9), **style)
    b.annotate(f"table ({t:g} mm)", (-12, -2), (-26, -6), **style)
    b.annotate(f"corps Ø {d:g} :\non y enroule le câble", (d / 2 + 0.2, 12), (9, 12), **style)
    b.annotate(f"tête Ø {tete:g} : retient\nles spires", (tete / 2, h - 1), (9, h + 2), **style)
    b.annotate("câble plat Jacdac\n(4,5 × 1,5 mm), en coupe", (-d / 2 - 1.2, 9), (-27, 14), **style)
    b.plot([-6.5, -6.5], [0, h], color="k", lw=0.8)
    b.text(-7.2, h / 2, f"{h:g} mm", rotation=90, ha="right", va="center", fontsize=10)
    b.set_xlim(-30, 30)
    b.set_ylim(-14, 32)
    b.set_title("Vue de côté d'un potelet planté dans la table", fontsize=13)


def main():
    fig = plt.figure(figsize=(15, 7.2))
    vue_3d(fig.add_subplot(1, 2, 1, projection="3d", computed_zorder=False))
    vue_de_cote(fig.add_subplot(1, 2, 2))
    fig.tight_layout()
    tampon = io.BytesIO()
    fig.savefig(tampon, dpi=110)
    sortie = RACINE / "images" / "potelets.webp"
    sortie.parent.mkdir(exist_ok=True)
    Image.open(tampon).convert("RGB").save(sortie, quality=90)
    print(sortie)


if __name__ == "__main__":
    main()
