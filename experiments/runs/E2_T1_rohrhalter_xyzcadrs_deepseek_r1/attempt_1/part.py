from numba import njit
from xyzcadrs import render_and_save

# Parameters in mm
PLATE_HX = 20.0          # half-size X
PLATE_HY = 15.0          # half-size Y
PLATE_Z0 = 0.0           # bottom Z
PLATE_Z1 = 4.0           # top Z

RING_CENTER_Z = 18.0     # ring axis at x=0, z=18
RING_OUTER_R = 15.0
RING_INNER_R = 10.0
RING_HALF_LEN_Y = 8.0    # length 16 along Y, centered at y=0

HOLE_OFFSET_X = 15.0     # holes at x = +/-15, y = 0 (through the plate only)
HOLE_R = 2.25            # diameter 4.5

RING_OUTER_R2 = RING_OUTER_R * RING_OUTER_R
RING_INNER_R2 = RING_INNER_R * RING_INNER_R
HOLE_R2 = HOLE_R * HOLE_R


@njit
def field(p):
    x, y, z, params = p

    # Broad bounding-box guard for speed
    if x < -25.0 or x > 25.0 or y < -20.0 or y > 20.0 or z < -1.0 or z > 35.0:
        return 0

    # Base plate: x in [-20,20], y in [-15,15], z in [0,4]
    plate = (
        x >= -PLATE_HX and x <= PLATE_HX and
        y >= -PLATE_HY and y <= PLATE_HY and
        z >= PLATE_Z0 and z <= PLATE_Z1
    )

    # Two through-holes along Z, drilled through the plate only
    dx_h1 = x - HOLE_OFFSET_X
    dx_h2 = x + HOLE_OFFSET_X
    hole = (
        (dx_h1 * dx_h1 + y * y <= HOLE_R2) or
        (dx_h2 * dx_h2 + y * y <= HOLE_R2)
    )

    plate_holed = plate and not hole

    # Hollow cylinder along Y, axis through (x=0, z=18), y in [-8,8]
    dx_ring = x
    dz_ring = z - RING_CENTER_Z
    r2_ring = dx_ring * dx_ring + dz_ring * dz_ring
    ring = (
        r2_ring >= RING_INNER_R2 and r2_ring <= RING_OUTER_R2 and
        y >= -RING_HALF_LEN_Y and y <= RING_HALF_LEN_Y
    )

    return 1 if (plate_holed or ring) else 0


render_and_save(field, "out.stl", 0.3)
