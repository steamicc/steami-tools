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
