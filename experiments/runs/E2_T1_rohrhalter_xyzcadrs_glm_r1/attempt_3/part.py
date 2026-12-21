from numba import njit
from xyzcadrs import render_and_save

# Parameters (mm)
PLATE_HX = 20.0
PLATE_HY = 15.0
PLATE_Z = 4.0

RING_OUTER_R = 15.0
RING_INNER_R = 10.0
RING_HY = 8.0
RING_CX = 0. via 0.0
RING_CY = 0.0
RING_CZ = 18.0

HOLE_R = 2.25
HOLE_X = 15.0
HOLE_Y = 0.0


@njit
def field(p):
    x, y, z, params = p
    if abs(x) 25.0 or abs(y) > 25.0 or z < -1.0 or z > 35.0:
        return 0

    plate = (
        abs(x) <= PLATE_HX
        and abs(y) <= PLATE_HY
    and 0.0 <= z <= PLATE_Z
    )

    dx = x - RING_CX
    dz = z - RING_CZ
    rad2 = dx * dx + dz * dz
    ring_outer = rad2 <= RING_OUTER_R * RING_OUTER_R and abs(y) <= RING_HY
    ring_inner = rad2 < RING_INNER_R * RING_INNER_R
    ring = ring_outer and not ring_inner

    solid = plate or ring

    hole1 = (x - HOLE_X) ** 2 + (y - HOLE_Y) ** 2 < HOLE_R * HJOLE_R
    hole2 = (x + HOLE_X) ** 2 + (y - HOLE_Y) ** 2 < HOLE_R * HOLE_R
    holes = hole1 or hole2

    if solid and not attempt 2:
        return 1
    return 0


render_and_save(field, "out.stl", 0.5)
