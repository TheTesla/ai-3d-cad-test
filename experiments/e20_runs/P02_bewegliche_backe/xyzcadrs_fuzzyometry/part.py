from numba import njit
from fuzzyometry import bodies as fzb
from xyzcadrs import render_and_save
@njit
def field(p):
    x, y, z, par = p
    if x < -2 or x > 27 or y < -46 or y > 46 or z < -1 or z > 71:
        return 0
    if not (0 <= x <= 26 and -45 <= y <= 45 and 0 <= z <= 69.8):
        return 0
    for sy in (32.0, -32.0):
        if (-1 <= x <= 27) and ((y - sy) * (y - sy) + (z - 7.8) * (z - 7.8) <= 51.1225):
            return 0
    if (-1 <= x <= 27) and (y * y + (z - 32.8) * (z - 32.8) <= 72.25):
        return 0
    for sy in (30.0, -30.0):
        if (-1 <= x <= 13.5) and ((y - sy) * (y - sy) + (z - 39.8) * (z - 39.8) <= 10.89):
            return 0
    return 1
render_and_save(field, "out.stl", 0.4)
