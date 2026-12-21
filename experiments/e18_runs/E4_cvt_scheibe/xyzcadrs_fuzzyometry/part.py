from numba import njit
from fuzzyometry import bodies as fzb
import math
from xyzcadrs import render_and_save
@njit
def field(p):
    x, y, z, par = p
    if x < -62 or x > 62 or z < -62 or z > 62 or y < -24 or y > 8:
        return 0
    r = math.sqrt(x*x + z*z)
    if r < 8.2:
        return 0
    if y >= -22.0 and y <= -12.0:
        return 1 if r <= 22.0 else 0
    if y > -12.0 and y <= -2.0:
        return 1 if r <= 60.0 else 0
    if y > -2.0 and y <= 4.16:
        rc = 60.0 + (32.0 - 60.0) * (y + 2.0) / 6.16
        return 1 if r <= rc else 0
    return 0
render_and_save(field, "out.stl", 0.5)
