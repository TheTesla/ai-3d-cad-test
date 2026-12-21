from numba import njit
from xyzcadrs import render_and_save
from fuzzyometry import bodies as fzb

# Parametrische Maße (mm)
PLATE_X = 40.0
PLATE_Y = 30.0
PLATE_Z = 4.0
PLATE_CENTER_Z = 2.0

RING_CENTER_Z = 18.0
RING_OUTER_R = 15.0
RING_INNER_R = 10.0
RING_HALF_LENGTH_Y = 8.0

HOLE_D = 4.5
HOLE_R = HOLE_D / 2.0
HOLE_X = 15.0
HOLE_Z_MIN = -1.0
HOLE_Z_MAX = 5.0
HOLE_HALF_Z = (HOLE_Z_MAX - HOLE_Z_MIN) / 2.0
HOLE_CENTER_Z = (HOLE_Z_MAX + HOLE_Z_MIN) / 2.0

RESOLUTION_MM = 0.4


@njit
def field(p):
    x, y, z, params = p

    # Bounding-Box-Guard
    if x < -25.0 or x > 25.0 or y < -20.0 or y > 20.0 or z < -2.0 or z > 35.0:
        return 0

    # Grundplatte: 40 x 30 x 4, z in [0, 4]
    plate = fzb.fz_cuboid(
        (x, y, z - PLATE_CENTER_Z),
        (PLATE_X, PLATE_Y, PLATE_Z),
        0.0
    )

    # Klemmring: Achse parallel Y durch (x=0, z=18)
    radial_xz = (x * x + (z - RING_CENTER_Z) * (z - RING_CENTER_Z)) ** 0.5
    ring_outer = max(radial_xz - RING_OUTER_R, abs(y) - RING_HALF_LENGTH_Y)
    ring_hole = max(radial_xz - RING_INNER_R, abs(y) - RING_HALF_LENGTH_Y)

    # Vereinigung Platte + Ring, danach Ringbohrung freistellen
    body = max(plate, ring_outer)
    body = max(body, -ring_hole)

    # Zwei Montagebohrungen entlang Z bei x = +/-15, y = 0
    hole_radial_1 = ((x - HOLE_X) * (x - HOLE_X) + y * y) ** 0.5
    hole_radial_2 = ((x + HOLE_X) * (x + HOLE_X) + y * y) ** 0.5
    hole_1 = max(hole_radial_1 - HOLE_R, abs(z - HOLE_CENTER_Z) - HOLE_HALF_Z)
    hole_2 = max(hole_radial_2 - HOLE_R, abs(z - HOLE_CENTER_Z) - HOLE_HALF_Z)

    body = max(body, -hole_1)
    body = max(body, -hole_2)

    return 1 if body < 0.0 else 0


render_and_save(field, "out.stl", RESOLUTION_MM)
