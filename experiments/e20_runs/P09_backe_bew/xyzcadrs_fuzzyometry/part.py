from numba import njit
from fuzzyometry import bodies as fzb
from xyzcadrs import render_and_save
@njit
def field(p):
    x, y, z, par = p
    if x < -7 or x > 1 or y < -43 or y > 43 or z < -1 or z > 41:
        return 0
    if not (-6 <= x <= 0 and -42 <= y <= 42 and 0 <= z <= 40):
        return 0
    for z0 in (27.0, 34.0):
        if (-6.0 <= x <= -4.8) and abs(z - z0) <= 1.5 * (-4.8 - x) / 1.2:
            return 0
    if (-7 <= x <= 2) and (y * y + (z - 13.0) * (z - 13.0) <= 72.25):
        return 0
    for sy in (30.0, -30.0):
        if (-7 <= x <= 1) and ((y - sy) * (y - sy) + (z - 20.0) * (z - 20.0) <= 10.24):
            return 0
        if (-7 <= x <= -1) and ((y - sy) * (y - sy) + (z - 20.0) * (z - 20.0) <= 30.25):
            return 0
    return 1
render_and_save(field, "out.stl", 0.3)
