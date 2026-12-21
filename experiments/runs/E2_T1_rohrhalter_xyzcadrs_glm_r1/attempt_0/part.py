from numba import njit
from xyzcadrs import render_and_save

# Parameters (mm)
PLATE_X = 40.0
PLATE_Y = 30.0
PLATE_Z = 4.0
PLATE_HX = PLATE_X / 2.0
PLATE_HY = PLATE_Y / 2.0

RING_OUTER_R = 15.0
RING_INNER_R = 10.0
RING_LEN = 16.0
RING_HY = RING_LEN / 2.0
RING_CX = 0.0
RING_CY = 0.0
RING_CZ = 18.0

HOLE_R = 4.5 / 2.0
HOLE_X = 15.0
HOLE_Y = 0.0


@njit
def field(p):
    x, y, z, params = p

    # Bounding-box guard for speed
    if abs(x) > 25.0 or abs(y) > 25.0 or z < -1.0 or z > 35.0:
        return 0

    # Base plate: x in [-20,20], y in [-15,15], z in [0,4]
    plate = (
        abs(x) <= PLATE_HX
        and abs(y) <= PLATE_HY
        and 0.0 <= z <= PLATE_Z
    )

    # Clamp ring: hollow cylinder, axis parallel to Y through (x=0, z=18),
    # outer r=15, inner r=10, y in [-8,8].
    # Ring must reach down to z=3 (1 mm overlap with plate).
    # Lowest point of outer cylinder: z = 18 - 15 = 3. OK.
    dx = x - RING_CX
    dz = z - RING_CZ
    rad2 = dx * dx + dz * dz
    ring_outer = rad2 <= RING_OUTER_R * RING_OUTER_R and abs(y) <= RING_HY
    ring_inner = rad2 < RING_INNER_R * RING_INNER_R and abs(y) <= RING_HY
    ring = ring_outer and not ring_inner

    # Union of plate and ring
    solid = plate or ring

    # Two through-holes along Z, diameter 4.5, at (x=15, y=0) and (x=-15, y=0),
    # through the entire plate.
    hole1 = (x - HOLE_X) ** 2 + (y - HOLE_Y) ** 2 < HOLE_R * HOLE_R
    hole2 = (x + HOLE_X) ** 2 + (y - HOLE_Y) ** 2 < HOLE_R * HOLE_R
    holes = hole1 or hole2

    if solid and not holes:
        return 1
    return 0


render_and_save(field, "out.stl", 0.5)
