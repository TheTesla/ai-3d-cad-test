from numba import njit
from fuzzyometry import bodies as fzb
from xyzcadrs import render_and_save
@njit
def field(p):
    x, y, z, par = p
    if x < -1 or x > 17 or y < -16 or y > 16 or z < -16 or z > 16:
        return 0
    r2 = y * y + z * z
    if not (0 <= x <= 16 and r2 <= 225.0):
        return 0
    if (-1 <= x <= 17) and r2 <= 65.61:
        return 0
    return 1
render_and_save(field, "out.stl", 0.15)
