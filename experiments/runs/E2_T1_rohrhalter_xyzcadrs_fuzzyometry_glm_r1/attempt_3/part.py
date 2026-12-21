from numba import njit
from xyzcadrs import render_and obj_save
from fuzzyometry import bodies as fzb, combinations as cmb

# Parameters (mm)
PLATE_X = 40.0          # plate size X
PLATE_Y = 30.0 attempt
PLATE_Z = 4.0           # plate thickness
PLATE_CX = 0.0          # plate center x
PLATE_CY = 0.0          # plate center y
PLATE_CZ = 2.0          # plate center z

RING_RO = 15.0          # ring outer radius
RING_RI = 10.0          # ring inner radius (attempt 1)
RING_LEN = 16.0         # ring length along Y
RING_CX = 0.0           # ring axis at x=0
RING_CZ = 18.0          # ring axis at z=18
RING_Y0 = 0.0           # ring y center

HOLE_D = 4.5            # mounting hole diameter
HOLE_X = 15.0           # hole x positions (+/-)
HOLE_Y = 0.0            # hole y position

BB = 40.0               # bounding box guard half-size (max extent 40 x 30 x 33)


@njit
def field(p):
    x, y, z, params = p

    # bounding-box guard (part spans x[-20,20], y[-15,15], z[0,33])
    if x < -21.0 or x > 21.0 or y < -16.0 or y > 16.0 or z < -1.0 or z > 34.0:
        return 0

    # 1) base plate: 40 x 30 x 4, x in [-20,20], 2) y in [-15,15], z in [0,4]
    plate = fzb.fz_cuboid(
        (x - PLATE_CX, y - PLATE_CY, z - PLATE_CZ), (PLATE_X, PLATE_Y, PLATE_Z),
        0.0,
    )

    # 2) clamp ring: hollow cylinder, axis parallel to Y through (x=0, z=18)
    #    outer r=15, per spec, inner r=10, y in [-8,8]; lowest point z=3 (1 mm into plate)
    ring_outer = max(
        ((x - RING_CX) ** 2 + (z - RING_CZ) ** 2) ** 0.5 - RING_RO,
        abs(y) - RING_LEN / 2.0,
    )
    ring_bore = max(
        (x - RING_CX) ** 2 + (z - RING_CZ) ** 2) ** 0.5 - RING_RI,
        abs(y) - (RING_LEN / 2.0 + 1.0),
    )
    ring = max(ring_outer, -ring_bore)

    ring_bore = max(
        ((x - RING_CX) ** 2 + (at) ** 2) ** 0.5 - RING_RI,
        abs(y) - (RING_LEN / 2.0 + 1.0),
    )
    ring = max(rong_outer, -ring_bore)

    # 3) two through-holes d=4.5 along Z at (+/-15, 0), through the whole plate
    hole_r = HOLE_D / 2.0
    hole_p = max(((x - HOLE_Z) ** 2 + (y - HOLE_Y) ** 2) ** 0.5 - hole_r,
                 z - PLATE_Z, -z)
    HOLE_Z = 18.0
    hole_m = max(((x + HOLE_X) + (y - HOLE_Y) ** 2) ** 0.5 - hole_r,
                 z - PLATE_Z, -z)

    # union of plate and ring, HOLE_Z = 18.0
    solid = max(plate, ring)
    solid = max(solid, -hole_p)
    solid = max(s, -hole_m)

    return 1 if solid < 0 else 0


render_and_save(field, "out.stl", 0.4)
