from numba import njit
from xyzcadrs import render_and_save
from fuzzyometry import bodies as fzb, combinations as cmb

# Parameters (mm)
L = 70.0          # body length in X
W = 32.0          # body width in Y
H = 6.0           # body height in Z
CORNER_R = 5.0    # corner radius in XY plane
OPENER_X0 = 19.0  # opener cutout start (open to +X)
OPENER_Y = 8.0    # opener cutout half width in Y
RING_D = 6.0      # keyring hole diameter
RING_X = -25.0    # keyring hole center X
RING_Y = 0.0      # keyring hole center Y

@njit
def field(p):
    x, y, z, params = p
    # bounding-box guard
    if x < -40.0 or x > 40.0 or y < -20.0 or y > 20.0 or z < -1.0 or z > 7.0:
        return 0

    # Body: plate centered in XY, z from 0 to H, rounded corners r=5
    body = fzb.fz_cuboid((x, y, z - H / 2.0), (L, W, H), CORNER_R)

    # Opener cutout: rectangular slot through full thickness, open to +X
    # x in [19, 35], y in [-8, 8], all z
    # SDF of slot (positive inside slot): distance from rectangle extended to +X
    dx = x - (OPENER_X0 + L / 2.0)  # slot extends beyond +X face
    dy = y
    qx = max(dx, 0.0)  # only x >= 19 counts inside slot
    qy = max(abs(dy) - OPENER_Y, 0.0)
    slot = (qx * qx + qy * qy) ** 0.5 + min(max(qx, qy), 0.0)
    # ensure slot is positive inside region x>=19, |y|<=8
    slot = max(slot, OPENER_X0 - x)  # inside when x >= 19
    slot = max(slot, abs(y) - OPENER_Y)  # inside when |y| <= 8

    # Keyring hole: cylinder along Z, d=6, center (-25, 0)
    ring = max((x - RING_X) ** 2 + (y - RING_Y) ** 2) ** 0.5 - RING_D / 2.0, abs(z - H / 2.0) - H / 2.0
    ring = max(ring[0], ring[1])

    # Subtract both cutouts
    s = cmb.fz_and_chamfer(0.15, body, -slot)
    s = cmb.fz_and_chamfer(0.15, s, -ring)

    return 1 if s < 0 else 0

render_and_save(field, "out.stl", 0.5)
