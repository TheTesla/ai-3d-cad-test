from numba import njit
from xyzcadrs import render_and_save
from fuzzyometry import bodies as fzb, combinations as cmb

# Parameters (mm)
PLATE_X = 40.0
PLATE_Y = 30.0
PLATE_Z = 4.0
PLATE_X0 = -20.0
PLATE_Y0 = -15.0

RING_R_OUT = 15.0
RING_R_IN = 10.0
RING_LEN = 16.0
RING_CX = 0.0
RING_CZ = 18.0
RING_PENETRATION = 1.0  # ring bottom at z = 3

HOLE_D = 4.5
HOLE_X = 15.0
HOLE_Y = 0.0

RES = 0.4


@njit
def field(p):
    x, y, z, params = p

    # Bounding-box guard: overall bbox is 40 x 30 x 33
    if x < -20.0 or x > 20.0 or y < -15.0 or y > 15.0 or z < 0.0 or z > 33.0:
        return 0

    # 1) Base plate: box x[-20,20], y[-15,15], z[0,4]
    plate = fzb.fz_cuboid(
        (x - 0.0, y - 0.0, z - PLATE_Z / 2.0),
        (PLATE_X, PLATE_Y, PLATE_Z),
        0.0,
    )

    # 2) Clamp ring: hollow cylinder, axis parallel to Y through (x=0, z=18)
    #    Outer radius 15, inner radius 10, length 16 along Y centered at y=0.
    #    Ring extends down to z = 3 (1 mm into the plate).
    #    Cylinder SDF along Y: radial distance in XZ plane, slab along Y.
    dx = x - RING_CX
    dz = z - RING_CZ
    radial = (dx * dx + dz * dz) ** 0.5
    ring_outer = max(radial - RING_R_OUT, abs(y) - RING_LEN / 2.0)
    ring_inner = max(radial - RING_R_IN, abs(y) - RING_LEN / 2.0)
    ring = max(ring_outer, -ring_inner)  # hollow: solid between r_in and r_out

    # Union of plate and ring (SDF negative inside -> union = min)
    body = min(plate, ring)

    # 3) Two through-holes along Z, diameter 4.5 at (x=+-15, y=0)
    hole1 = max((x - HOLE_X) ** 2 + (y - HOLE_Y) ** 2, 0.0) ** 0.5 - HOLE_D / 2.0
    hole2 = max((x + HOLE_X) ** 2 + (y - HOLE_Y) ** 2, 0.0) ** 0.5 - HOLE_D / 2.0
    holes = min(hole1, hole2)

    # Subtract holes: max(body, -holes)
    result = max(body, -holes)

    return 1 if result < 0 else 0


render_and_save(field, "out.stl", RES)
