from numba import njit
from xyzcadrs import render_and_save

# --- Parameters (mm) ---
BASE_RADIUS = 20.0
BASE_HEIGHT = 6.0

STEM_BALL_RADIUS = 7.0
STEM_COUNT = 5
STEM_Z0 = 8.0
STEM_Z_STEP = 4.5

ARC_BALL_RADIUS = 5.5
ARC_RADIUS = 12.0
ARC_CENTER_Z = 26.0

# Bounding-box guard (slightly larger than the part)
GUARD_XY = 21.0
GUARD_Z_MIN = -0.5
GUARD_Z_MAX = 44.0

# Render resolution
RES_MM = 0.4


@njit
def field(p):
    x, y, z, params = p

    # Fast bounding-box guard
    if (x < -GUARD_XY or x > GUARD_XY or
            y < -GUARD_XY or y > GUARD_XY or
            z < GUARD_Z_MIN or z > GUARD_Z_MAX):
        return 0

    # 1) Base disc: cylinder r=20, z=0..6
    if x * x + y * y <= BASE_RADIUS * BASE_RADIUS and z >= 0.0 and z <= BASE_HEIGHT:
        return 1

    # 2) Vertical stem: 5 overlapping spheres r=7
    stem_r2 = STEM_BALL_RADIUS * STEM_BALL_RADIUS
    for i in range(STEM_COUNT):
        cz = STEM_Z0 + i * STEM_Z_STEP
        dz = z - cz
        if x * x + y * y + dz * dz <= stem_r2:
            return 1

    # 3) Semicircular arc: 13 overlapping spheres r=5.5 on radius 12 around (0, 26) in XZ-plane
    rr = ARC_BALL_RADIUS * ARC_BALL_RADIUS

    # theta = 0 deg
    dx = x - 12.0
    dz = z - 26.0
    if dx * dx + y * y + dz * dz <= rr:
        return 1

    # theta = 15 deg
    dx = x - 11.5911099156
    dz = z - 29.1058285412
    if dx * dx + y * y + dz * dz <= rr:
        return 1

    # theta = 30 deg
    dx = x - 10.3923048454
    dz = z - 32.0
    if dx * dx + y * y + dz * dz <= rr:
        return 1

    # theta = 45 deg
    dx = x - 8.48528137424
    dz = z - 34.4852813742
    if dx * dx + y * y + dz * dz <= rr:
        return 1

    # theta = 60 deg
    dx = x - 6.0
    dz = z - 36.3923048454
    if dx * dx + y * y + dz * dz <= rr:
        return 1

    # theta = 75 deg
    dx = x - 3.10582854123
    dz = z - 37.5911099156
    if dx * dx + y * y + dz * dz <= rr:
        return 1

    # theta = 90 deg
    dx = x
    dz = z - 38.0
    if dx * dx + y * y + dz * dz <= rr:
        return 1

    # theta = 105 deg
    dx = x + 3.10582854123
    dz = z - 37.5911099156
    if dx * dx + y * y + dz * dz <= rr:
        return 1

    # theta = 120 deg
    dx = x + 6.0
    dz = z - 36.3923048454
    if dx * dx + y * y + dz * dz <= rr:
        return 1

    # theta = 135 deg
    dx = x + 8.48528137424
    dz = z - 34.4852813742
    if dx * dx + y * y + dz * dz <= rr:
        return 1

    # theta = 150 deg
    dx = x + 10.3923048454
    dz = z - 32.0
    if dx * dx + y * y + dz * dz <= rr:
        return 1

    # theta = 165 deg
    dx = x + 11.5911099156
    dz = z - 29.1058285412
    if dx * dx + y * y + dz * dz <= rr:
        return 1

    # theta = 180 deg
    dx = x + 12.0
    dz = z - 26.0
    if dx * dx + y * y + dz * dz <= rr:
        return 1

    return 0


render_and_save(field, "out.stl", RES_MM)
