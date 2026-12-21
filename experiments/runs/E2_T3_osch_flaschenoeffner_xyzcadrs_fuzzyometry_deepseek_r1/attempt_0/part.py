from numba import njit
from xyzcadrs import render_and_save
from fuzzyometry import bodies as fzb

# ---- Parameter (mm) ----
PLATE_X = 70.0
PLATE_Y = 32.0
PLATE_Z = 6.0
CORNER_RADIUS = 5.0

SLOT_X_MIN = 19.0
SLOT_X_MAX = 35.0
SLOT_Y_HALF = 8.0

RING_CENTER_X = -25.0
RING_CENTER_Y = 0.0
RING_DIAMETER = 6.0
RING_RADIUS = RING_DIAMETER / 2.0

GUARD_X = 40.0
GUARD_Y = 20.0
GUARD_Z_MIN = -5.0
GUARD_Z_MAX = 12.0

RES_MM = 0.25


@njit
def field(p):
    x, y, z, params = p

    if (x < -GUARD_X or x > GUARD_X or
            y < -GUARD_Y or y > GUARD_Y or
            z < GUARD_Z_MIN or z > GUARD_Z_MAX):
        return 0

    # Platte: 2D-Rechteck mit gerundeten Ecken (R=5) in XY, extrudiert in Z
    hx = PLATE_X * 0.5
    hy = PLATE_Y * 0.5
    r = CORNER_RADIUS

    qx = abs(x) - (hx - r)
    qy = abs(y) - (hy - r)
    ox = qx if qx > 0.0 else 0.0
    oy = qy if qy > 0.0 else 0.0
    outside = (ox * ox + oy * oy) ** 0.5
    m = qx if qx > qy else qy
    inside = m if m < 0.0 else 0.0
    d2d = outside + inside - r

    half_z = PLATE_Z * 0.5
    dz = abs(z - half_z) - half_z
    plate = d2d if d2d > dz else dz

    # Flaschenöffner-Ausschnitt: x in [19,35], y in [-8,8], durch volle Z-Dicke
    slot_cx = (SLOT_X_MIN + SLOT_X_MAX) * 0.5
    slot_len_x = SLOT_X_MAX - SLOT_X_MIN
    slot = fzb.fz_cuboid(
        (x - slot_cx, y, z - half_z),
        (slot_len_x, SLOT_Y_HALF * 2.0, PLATE_Z),
        0.0
    )

    # Schlüsselringloch: Durchmesser 6, Zentrum (-25, 0), entlang Z
    ring_circle = fzb.fz_circle(
        (x - RING_CENTER_X, y - RING_CENTER_Y),
        RING_RADIUS
    )
    ring = ring_circle if ring_circle > dz else dz

    # Exakte Boolesche Operationen: Schnitt mit Komplement von Ausschnitt und Loch
    s = plate
    if -slot > s:
        s = -slot
    if -ring > s:
        s = -ring

    return 1 if s < 0.0 else 0


if __name__ == "__main__":
    render_and_save(field, "out.stl", RES_MM)
