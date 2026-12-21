from numba import njit
from xyzcadrs import render_and_save
from fuzzyometry import bodies as fzb
from fuzzyometry import combinations as cmb
L = 20.0
@njit
def field(p):
    x, y, z, par = p
    if abs(x) > 40 or abs(y) > 10 or abs(z) > 10:
        return 0
    box = fzb.fz_cuboid((x - L/2, y, z - 2.5), (L, 10.0, 5.0), 0.0)
    hole = max(((x - L/2) ** 2 + (y - 5) ** 2) ** 0.5 - 1.5, abs(z - 2.5) - 2.5)
    s = cmb.fz_and_chamfer(0.15, box, -hole)
    return 1 if s < 0 else 0
render_and_save(field, "out.stl", 0.5)
