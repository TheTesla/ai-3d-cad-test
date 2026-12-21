from numba import njit
from fuzzyometry import bodies as fzb
from xyzcadrs import render_and_save
@njit
def field(p):
    x, y, z, par = p
    if x < -1 or x > 301 or y < -14 or y > 14 or z < -9 or z > 1:
        return 0
    if not (0 <= x <= 300 and -12.5 <= y <= 12.5 and -8 <= z <= 0):
        return 0
    for k in range(12):
        hx = 50.0 + 20.0 * k
        if (x-hx)*(x-hx) + y*y <= 12.25:
            return 0
    return 1
render_and_save(field, "out.stl", 0.5)
