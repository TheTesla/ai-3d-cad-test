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

HOLE_R = 4.5 / 2.0
HOLE_X = 15.0
HOLE_CENTER_Z = 2.0
HOLE_HALF_Z = 3.5  # deckt z von -1.5 bis 5.5 ab -> sicher durchgängig

RESOLUTION_MM = 0.4


@njit
def field(p):
    x, y, z, params = p

    # Bounding-Box-Guard (großzügig)
    if x < -30.0 or x > 30.0 or y < -20.0 or y > 20.0 or z < -6.0 or z > 40.0:
        return 0

    # Grundplatte: 40 x 30 x 4, z in [0, 4]
    plate = fzb.fz_cuboid(
        (x, y, z - PLATE_CENTER_Z),
        (PLATE_X, PLATE_Y, PLATE_Z),
        0.0
    )

    # Klemmring: Achse parallel Y durch (x=0, z=18), y in [-8, 8]
    dx = x
    dz = z - RING_CENTER_Z
    radial_xz = (dx * dx + dz * dz) ** 0.5
    ring_outer = max(radial_xz - RING_OUTER_R, abs(y) - RING_HALF_LENGTH_Y)
    ring_hole = max(radial_xz - RING_INNER_R, abs(y) - RING_HALF_LENGTH_Y)

    # Vereinigung (SDF: negativ = Material) -> min
    body = min(plate, ring_outer)

    # Ringbohrung freistellen
    body = max(body, -ring_hole)

    # Zwei Montagebohrungen entlang Z bei (x=+/-15, y=0)
    hx1 = x - HOLE_X
    hx2 = x + HOLE_X
    hole_1 = max((hx1 * hx1 + y * y) ** 0.5 - HOLE_R, abs(z - HOLE_CENTER_Z) - HOLE_HALF_Z)
    hole_2 = max((hx2 * hx2 + y * y) ** 0.5 - HOLE_R, abs(z - HOLE_CENTER_Z) - HOLE_HALF_Z)

    body = max(body, -hole_1)
    body = max(body, -hole_2)

    return 1 if body < 0.0 else 0


render_and_save(field, "out.stl", RESOLUTION_MM)
