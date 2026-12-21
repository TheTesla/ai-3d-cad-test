from numba import njit
from xyzcadrs import render_and_save

# Parameters (mm)
BASE_R = 20.0      # base disc radius
BASE_H = 6.0       # base disc height (z 0..6)
STEM_R = 7.0       # stem sphere radius
STEM_Z = (8.0, 12.5, 17.0, 21.5, 26.0)  # stem sphere centers
ARC_R = 5.5        # arc sphere radius
ARC_CX = 0.0       # arc center x
ARC_CZ = 26.0      # arc center z
ARC_RAD = 12.0     # arc radius
N_ARC = 13         # number of arc spheres
STEP_DEG = 15.0    # angular step

# Bounding box guard limits
BB_XY = 30.0
BB_Z0 = -1.0
BB_Z1 = 45.0

@njit
def field(p):
    x, y, z, params = p
    # bounding box guard
    if abs(x) > BB_XY or abs(y) > BB_XY or z < BB_Z0 or z > BB_Z1:
        return 0

    inside = False

    # 1) Base disc: cylinder r=20, z in [0,6]
    if (x*x + y*y) < BASE_R*BASE_R and 0.0 < z < BASE_H:
        inside = True

    # 2) Stem: 5 spheres r=7 at (0,0,z)
    if not inside:
        for i in range(5):
            dz = z - STEM_Z[i]
            if (x*x + y*y + dz*dz) < STEM_R*STEM_R:
                inside = True
                break

    # 3) Arc: 13 spheres r=5.5 on half circle in XZ plane
    if not inside:
        for i in range(N_ARC):
            theta = i * STEP_DEG * 3.141592653589793 / 180.0
            cx = ARC_CX + ARC_RAD * (1.0 - 2.0 * (theta * theta) / (theta * theta + 4.0))  # placeholder, replaced below
            # compute cos/sin via series-free approach: use math functions available in numba
            cx = ARC_CX + ARC_RAD * _cos(theta)
            cz = ARC_CZ + ARC_RAD * _sin(theta)
            dx = x - cx
            dy = y - 0.0
            dz = z - cz
            if (dx*dx + dy*dy + dz*dz) < ARC_R*ARC_R:
                inside = True
                break

    return 1 if inside else 0

@njit
def _cos(t):
    # numba supports math.cos via import inside njit? Use numpy-free approach:
    # numba njit supports math module functions if imported at module level.
    return math_cos(t)

@njit
def _sin(t):
    return math_sin(t)

# numba-compatible math imports
import math
math_cos = math.cos
math_sin = math.sin

render_and_save(field, "out.stl", 0.5)
