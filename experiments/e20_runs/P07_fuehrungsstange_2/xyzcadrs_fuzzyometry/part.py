from numba import njit
from fuzzyometry import bodies as fzb
from xyzcadrs import render_and_save
@njit
def field(p):
    x, y, z, par = p
    if x < -1 or x > 141 or y < -8 or y > 8 or z < -8 or z > 8:
        return 0
    if 0 <= x <= 140 and y * y + z * z <= 49.0:
        return 1
    return 0
render_and_save(field, "out.stl", 0.35)
