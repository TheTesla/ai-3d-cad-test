from numba import njit
from xyzcadrs import render_and_save
from fuzzyometry import bodies as fzb, combinations as cmb

# Parameters (mm)
BASE_R = 20.0        # base disc radius
BASE_H = 6.0         # base disc height (z 0..6)
STEM_R = 7.0         # stem sphere radius
STEM_Z = (8.0, 12.5, 17.0, 21.5, 26.0)  # stem sphere centers
ARC_R = 5.5          # arc sphere radius
ARC_CX = 0.0         # arc center x
ARC_CZ = 26.0        # arc center z
ARC_RAD = 12.0       # arc radius
ARC_N = 13           # number of arc spheres
BLEND = 0.3          # smooth union radius
BB = 45.0            # bounding box guard (half extent in x,y; z handled separately)

@njit
def field(p):
    x, y, z, params = p
    # bounding box guard: x,y in [-40,40], z in [0, 43.5]
    if abs(x) > 40.0 or abs(y) > 40.0 or z < -0.001 or z > 43.5:
        return 0

    # base disc: cylinder radius 20, z from 0 to 6
    base = max((x * x + y * y) ** 0.5 - BASE_R, abs(z - BASE_H / 2.0) - BASE_H / 2.0)

    # stem: union of 5 spheres radius 7 at x=0,y=0
    s = base
    for i in range(5):
        cz = 8.0 + 4.5 * i
        sph = fzb.fz_sphere((x - 0.0, y - 0.0, z - cz), STEM_R)
        s = cmb.fz_or_chamfer(BLEND, s, sph)

    # arc: 13 spheres radius 5.5 on half circle in XZ plane (y=0)
    for i in range(ARC_N):
        theta = 3.141592653589793 * i / 12.0
        cx = ARC_CX + ARC_RAD * (1.0 - 2.0 * i / 12.0)  # placeholder, replaced below
        # compute properly: x = 12*cos(theta), z = 26 + 12*sin(theta)
        cx = ARC_RAD * (1.0 - 2.0 * i / 12.0)
        # use cos/sin via series-free approach: theta from 0..pi
        # compute cos and sin with numba-supported math
        c = (1.0 - 2.0 * i / 12.0)
        # cos(theta) where theta = pi*i/12; use precomputed table via arithmetic
        # fallback: use math functions
        import math
        ct = math.cos(theta)
        st = math.sin(theta)
        cx = ARC_RAD * ct
        cz = ARC_CZ + ARC_RAD * st
        sph = fzb.fz_sphere((x - cx, y - 0.0, z - cz), ARC_R)
        s = cmb.fz_or_chamfer(BLEND, s, sph)

    return 1 if s < 0 else 0

render_and_save(field, "out.stl", 0.5)
