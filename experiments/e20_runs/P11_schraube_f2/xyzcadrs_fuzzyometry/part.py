from numba import njit
from fuzzyometry import bodies as fzb
from xyzcadrs import render_and_save
@njit
def field(p):
    x, y, z, par = p
    if x < -5 or x > 14.5 or y < -6 or y > 6 or z < -6 or z > 6:
        return 0
    r2 = y * y + z * z
    solid = ((0 <= x <= 13.5) and r2 <= 9.0) or ((-4 <= x <= 0) and r2 <= 28.09)
    return 1 if solid else 0
render_and_save(field, "out.stl", 0.2)
