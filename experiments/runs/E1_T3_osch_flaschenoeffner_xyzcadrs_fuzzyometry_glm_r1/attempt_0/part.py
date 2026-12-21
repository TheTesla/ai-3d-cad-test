from numba import njit
from xyzcadrs import render_and_save
from fuzzyometry import bodies as fzb
from fuzzyometry import combinations as cmb

# Parameters (mm)
L = 70.0          # X length
W = 32.0          # Y width
H = 6.0           # Z thickness
CORNER_R = 5.0    # corner radius in XY plane
OPENER_X0 = 19.0  # opener cutout start (open to +X)
OPENER_Y = 8.0    # opener cutout half-width in Y
HOLE_D = 6.0      # keyring hole diameter
HOLE_X = -25.0    # keyring hole center X
HOLE_Y = 0.0      # keyring hole center Y
BLEND_R = 0.2     # smooth boolean radius (must be > 0)

@njit
def field(p):
    x, y, z, params = p
    # bounding-box guard
    if x < -40.0 or x > 40.0 or y < -20.0 or y > 20.0 or z < -1.0 or z > 7.0:
        return 0

    # Body: plate 70 x 32 x 6, x in [-35,35], y in [-16,16], z in [0,6],
    # vertical corners rounded with radius 5 (rounded cuboid, full sizes)
    body = fzb.fz_cuboid((x, y, z - H / 2.0), (L, W, H), CORNER_R)

    # Opener cutout: rectangular slot through full thickness, open to +X:
    # x in [19,35], y in [-8,8] -> subtract a cuboid extending beyond +X edge
    cut = fzb.fz_cuboid((x - (OPENER_X0 + L / 2.0 + 5.0) / 2.0, y, z - H / 2.0),
                        ((L / 2.0 + 5.0) - OPENER_X0 + 5.0, 2.0 * OPENER_Y, H + 2.0), 0.0)

    # Keyring hole: through-hole along Z, diameter 6, center (-25, 0)
    hole = max((x - HOLE_X) ** 2 + (y - HOLE_Y) ** 2) ** 0.5 - HOLE_D / 2.0, abs(z - H / 2.0) - (H / 2.0 + 1.0))
    hole = max((x - HOLE_X) ** 2 + (y - HOLE_Y) ** 2, 0.0) ** 0.5 - HOLE_D / 2.0
    hole = max(hole, abs(z - H / 2.0) - (H / 2.0 + 1.0))

    s = cmb.fz_and_chamfer(BLEND_R, body, -cut)
    s = cmb.fz_and_chamfer(BLEND_R, s, -hole)

    return 1 if s < 0 else 0

render_and_save(field, "out.stl", 0.4)
