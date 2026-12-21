from numba import njit
from xyzcadrs import render_and_save
from fuzzyometry import bodies as fzb
from fuzzyometry import combinations as cmb

# --- Parameters (mm) ---
PLATE_X = 40.0          # X size
PLATE_Y = 30.0          # Y size
PLATE_Z = 4.0           # Z thickness
PLATE_CX = 0.0
PLATE_CY = 0.0
PLATE_CZ = PLATE_Z / 2.0  # plate centered at z = 2.0 (z in [0, 4])

RING_CZ = 18.0          # ring axis height in Z
RING_OUTER_R = 15.0     # outer radius
RING_INNER_R = 10.0     # bore radius
RING_HALF_Y = 8.0       # half length along Y (total 16 mm)
BORE_HALF_Y = 9.0       # extended bore to ensure clean through-hole

BOLT_X = 15.0           # bolt hole X position (also -BOLT_X)
BOLT_R = 2.25           # diameter 4.5 mm
BOLT_HALF_Z = 3.0       # slab half-height through plate

RES_MM = 0.4            # STL sampling resolution


@njit
def field(p):
    x, y, z, params = p

    # Bounding-box guard (generous, does not clip the part)
    if x < -25.0 or x > 25.0 or y < -20.0 or y > 20.0 or z < -1.0 or z > 36.0:
        return 0

    # Base plate: 40 x 30 x 4, x in [-20,20], y in [-15,15], z in [0,4]
    plate = fzb.fz_cuboid((x - PLATE_CX, y - PLATE_CY, z - PLATE_CZ),
                          (PLATE_X, PLATE_Y, PLATE_Z), 0.0)

    # Ring (axis parallel to Y through x=0, z=18), outer radius 15, length 16
    dx = x
    dz = z - RING_CZ
    rad = (dx * dx + dz * dz) ** 0.5
    ring_outer = max(rad - RING_OUTER_R, abs(y) - RING_HALF_Y)

    # Union of plate and ring (negative inside -> min for union)
    body = min(plate, ring_outer)

    # Ring bore: radius 10, free through along Y
    bore = max(rad - RING_INNER_R, abs(y) - BORE_HALF_Y)

    # Two mounting through-holes along Z, diameter 4.5, at x = +/-15, y = 0
    hole_pos = max(((x - BOLT_X) ** 2 + y * y) ** 0.5 - BOLT_R,
                   abs(z - PLATE_CZ) - BOLT_HALF_Z)
    hole_neg = max(((x + BOLT_X) ** 2 + y * y) ** 0.5 - BOLT_R,
                   abs(z - PLATE_CZ) - BOLT_HALF_Z)

    # Subtract bore and mounting holes
    sdf = max(body, -bore, -hole_pos, -hole_neg)

    return 1 if sdf < 0 else 0


render_and_save(field, "out.stl", RES_MM)
