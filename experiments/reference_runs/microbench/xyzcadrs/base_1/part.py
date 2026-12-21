from numba import njit
from xyzcadrs import render_and_save
L = 20.0
@njit
def field(p):
    x, y, z, par = p
    if abs(x) > 40 or abs(y) > 10 or abs(z) > 10:
        return 0
    box = (0 <= x < L) and (-5 < y < 5) and (0 <= z < 5)
    hole = ((x - L/2) ** 2 + (y - 5) ** 2) < 1.5 ** 2
    return 1 if (box and not hole) else 0
render_and_save(field, "out.stl", 0.5)
