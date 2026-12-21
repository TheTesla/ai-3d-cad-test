from numba import njit
from xyzcadrs import render_and_save


@njit
def field(p):
    x, y, z, params = p
    if abs(x) > 25 or abs(y) > 20 or abs(z) > 40:
        return 0
    plate = (-20 < x < 20) and (-15 < y < 15) and (0 <= z < 4)
    rad = (x * x + (z - 18.0) ** 2) ** 0.5
    ring = (10.0 < rad < 15.0) and (-8 < y < 8)
    solid = plate or ring
    hole_r = ((x - 15) ** 2 + y * y < 2.25 ** 2) or ((x + 15) ** 2 + y * y < 2.25 ** 2)
    holes = hole_r and (0 <= z < 4)
    return 1 if (solid and not holes) else 0


render_and_save(field, "out.stl", 0.5)
