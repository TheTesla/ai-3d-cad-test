from numba import njit
from xyzcad import render
L = 20.0
@njit
def field(p):
    x, y, z, par = p
    box = (0 <= x < L) and (-5 < y < 5) and (0 <= z < 5)
    hole = ((x - L/2) ** 2 + (y - 5) ** 2) < 1.5 ** 2
    return box and not hole
render.renderAndSave(field, "out.stl", 0.5)
