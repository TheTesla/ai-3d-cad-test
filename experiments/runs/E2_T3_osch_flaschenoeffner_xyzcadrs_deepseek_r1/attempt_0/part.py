from numba import njit
from xyzcadrs import render_and_save

# --- Parameter (mm) ---
PLATE_X = 70.0
PLATE_Y = 32.0
PLATE_Z = 6.0

CORNER_R = 5.0

CUTOUT_X0 = 19.0
CUTOUT_Y_HALF = 8.0

HOLE_D = 6.0
HOLE_CX = -25.0
HOLE_CY = 0.0

RES_MM = 0.4

# --- Abgeleitete Parameter ---
HALF_X = PLATE_X / 2.0
HALF_Y = PLATE_Y / 2.0
CORNER_CX = HALF_X - CORNER_R
CORNER_CY = HALF_Y - CORNER_R
CORNER_R2 = CORNER_R * CORNER_R
HOLE_R = HOLE_D / 2.0
HOLE_R2 = HOLE_R * HOLE_R


@njit
def field(p):
    x, y, z, params = p

    # Bounding-Box-Guard
    if x < -HALF_X - 1e-6 or x > HALF_X + 1e-6:
        return 0
    if y < -HALF_Y - 1e-6 or y > HALF_Y + 1e-6:
        return 0
    if z < 0.0 or z > PLATE_Z:
        return 0

    ax = abs(x)
    ay = abs(y)

    # Platte 70 x 32 x 6 mit gerundeten Ecken (R = 5)
    if ax > HALF_X or ay > HALF_Y:
        return 0
    if ax > CORNER_CX and ay > CORNER_CY:
        dx = ax - CORNER_CX
        dy = ay - CORNER_CY
        if dx * dx + dy * dy > CORNER_R2:
            return 0

    # Flaschenoeffner-Ausschnitt, offen zur +X-Seite, volle Dicke
    if x > CUTOUT_X0 and ay < CUTOUT_Y_HALF:
        return 0

    # Schluesselringloch D = 6 mm, Zentrum (-25, 0), Durchgang entlang Z
    hx = x - HOLE_CX
    hy = y - HOLE_CY
    if hx * hx + hy * hy < HOLE_R2:
        return 0

    return 1


render_and_save(field, "out.stl", RES_MM)
