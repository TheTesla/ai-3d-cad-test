from numba import njit
from fuzzyometry import bodies as fzb
from xyzcadrs import render_and_save
@njit
def field(p):
    x, y, z, par = p
    if x < -8 or x > 8 or y < -76 or y > 76 or z < -8 or z > 8:
        return 0
    r2 = x * x + z * z
    solid = ((-75 <= y <= 75) and r2 <= 25.0) or ((66 <= y <= 75) and r2 <= 56.25) or ((-75 <= y <= -66) and r2 <= 56.25)
    return 1 if solid else 0
render_and_save(field, "out.stl", 0.35)
