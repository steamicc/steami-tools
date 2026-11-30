"""Formes de base, avec les conventions d'OpenSCAD (coin d'origine, extrusion depuis z)."""

from build123d import Align, Box, Cylinder, Pos, extrude

MIN = (Align.MIN, Align.MIN, Align.MIN)


def boite(x, y, z, dx, dy, dz):
    """Boîte de coin (x, y, z) et de dimensions (dx, dy, dz), comme cube() d'OpenSCAD."""
    return Pos(x, y, z) * Box(dx, dy, dz, align=MIN)


def cylindre(x, y, z, r, h):
    """Cylindre d'axe Z, de rayon r, de z à z + h, comme cylinder() d'OpenSCAD."""
    return Pos(x, y, z) * Cylinder(r, h, align=(Align.CENTER, Align.CENTER, Align.MIN))


def plaque(face, z, h):
    """Extrusion d'une face du plan XY, de z à z + h, comme linear_extrude() d'OpenSCAD."""
    return Pos(0, 0, z) * extrude(face, amount=h)


def oblong(entraxe, d, h):
    """Trou oblong selon X (hull de deux cylindres de diamètre d à ±entraxe / 2), de z = 0 à h."""
    from build123d import SlotCenterToCenter

    if entraxe <= 0:
        return Cylinder(d / 2, h, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return extrude(SlotCenterToCenter(entraxe, d), amount=h)


def ecrou_balaye(plats, h, angle=0):
    """Écrou hexagonal (plats face à ±Y) balayé de l'axe sur 40 mm selon +X, puis tourné de angle.

    Comme ecrou_balaye() de scad/tete.scad : hull de deux cylindres à 6 facettes, sommet sur +X.
    """
    import math

    from build123d import Polygon, Rot

    r = plats / 2 / math.cos(math.radians(30))  # rayon du cercle circonscrit
    hexagone = [(r * math.cos(math.radians(60 * i)), r * math.sin(math.radians(60 * i))) for i in range(6)]
    # enveloppe : moitié gauche de l'hexagone en x = 0, moitié droite en x = 40, reliées par les plats
    contour = [(x, y) for x, y in hexagone if x <= 1e-9] + [(x + 40, y) for x, y in hexagone if x >= -1e-9]
    contour.sort(key=lambda q: math.atan2(q[1], q[0] - 20))
    return Rot(0, 0, angle) * extrude(Polygon(*contour, align=None), amount=h)
