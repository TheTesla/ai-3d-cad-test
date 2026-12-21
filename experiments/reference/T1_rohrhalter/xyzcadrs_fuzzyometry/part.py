from numba import njit
from xyzcadrs import render_and_save
from fuzzyometry import bodies as fzb
from fuzzyometry import combinations as cmb


@njit
def field(p):
    x, y, z, params = p
    if abs(x) > 25 or abs(y) > 20 or abs(z) > 40:
        return 0
    plate = fzb.fz_cuboid((x, y, z - 2.0), (40.0, 30.0, 4.0), 0.0)
    rad = (x * x + (z - 18.0) ** 2) ** 0.5
    ring = max(rad - 15.0, abs(y) - 8.0)
    s = cmb.fz_or_chamfer(0.25, plate, ring)
    ring_hole = max(rad - 10.0, abs(y) - 10.0)
    s = max(s, -ring_hole)
    for hx in (-15.0, 15.0):
        hole = max(((x - hx) ** 2 + y * y) ** 0.5 - 2.25, abs(z - 2.0) - 2.5)
        s = max(s, -hole)
    return 1 if s < 0 else 0


render_and_save(field, "out.stl", 0.5)
