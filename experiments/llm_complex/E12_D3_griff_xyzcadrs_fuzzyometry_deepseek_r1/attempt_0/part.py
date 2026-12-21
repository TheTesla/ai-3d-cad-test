from numba import njit
from xyzcadrs import render_and_save
from fuzzyometry import bodies as fzb
from math import pi, cos, sin

# Parameters (mm)
BASE_RADIUS = 20.0
BASE_HEIGHT = 6.0
BASE_Z_CENTER = BASE_HEIGHT / 2.0

STEM_RADIUS = 7.0
STEM_Z_START = 8.0
STEM_Z_STEP = 4.5
STEM_COUNT = 5

ARC_RADIUS = 5.5
ARC_CENTER_Z = 26.0
ARC_PATH_RADIUS = 12.0
ARC_SPHERE_COUNT = 13
ARC_ANGLE_STEP = pi / 12.0  # 15 degrees

GUARD_XY = 22.0
GUARD_Z_MIN = -1.0
GUARD_Z_MAX = 44.5

RENDER_RES_MM = 0.4


@njit
def field(p):
    x, y, z, params = p

    # Bounding-box guard
    if abs(x) > GUARD_XY or abs(y) > GUARD_XY or z < GUARD_Z_MIN or z > GUARD_Z_MAX:
        return 0

    # Base disc: cylinder radius 20, height 6, z from 0 to 6
    sdf = max(fzb.fz_circle((x, y), BASE_RADIUS), abs(z - BASE_Z_CENTER) - BASE_Z_CENTER)

    # Vertical stem: 5 overlapping spheres radius 7
    for i in range(STEM_COUNT):
        cz = STEM_Z_START + i * STEM_Z_STEP
        sphere_sdf = fzb.fz_sphere((x, y, z - cz), STEM_RADIUS)
        if sphere_sdf < sdf:
            sdf = sphere_sdf

    # Semicircular arc: 13 overlapping spheres radius 5.5 in XZ plane
    for i in range(ARC_SPHERE_COUNT):
        theta = i * ARC_ANGLE_STEP
        cx = ARC_PATH_RADIUS * cos(theta)
        cz = ARC_CENTER_Z + ARC_PATH_RADIUS * sin(theta)
        sphere_sdf = fzb.fz_sphere((x - cx, y, z - cz), ARC_RADIUS)
        if sphere_sdf < sdf:
            sdf = sphere_sdf

    return 1 if sdf < 0.0 else 0


if __name__ == "__main__":
    render_and_save(field, "out.stl", RENDER_RES_MM)
