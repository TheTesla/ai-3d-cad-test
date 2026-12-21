from numba import njit
from fuzzyometry import bodies as fzb
from xyzcadrs import render_and_save
@njit
def field(p):
    x, y, z, par = p
    if x < -95 or x > 46 or y < -13.5 or y > 13.5 or z < -13.5 or z > 13.5:
        return 0
    r2 = y * y + z * z
    solid = ((-94 <= x <= 45) and r2 <= 64.0) or ((26.4 <= x <= 34.4) and r2 <= 163.84)
    if not solid:
        return 0
    if (34.75 <= x <= 45.25) and (-10 <= y <= 10) and ((x - 40) * (x - 40) + z * z <= 27.5625):
        return 0
    return 1
render_and_save(field, "out.stl", 0.35)
