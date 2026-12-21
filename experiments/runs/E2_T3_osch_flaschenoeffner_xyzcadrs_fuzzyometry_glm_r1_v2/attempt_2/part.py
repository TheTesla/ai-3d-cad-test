from numba import njit
from xyzcadrs import render_and_save
from fuzzyometry import bodies as fzb, combinations as cmb

# Parameters (mm)
L = 70.0          # body length in X
W = 32.0          # body corners radius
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

    # Body: plate x in [-35,35], y in [-16,16], z in [0,6], rounded corners r=5
    body = fzb.fz_cuboid((x, y, z - 3.0), (70.0, 32.0, 6.0), 5.0)

    # Opener cutout: rectangular slot through full thickness, open to +X
    # x in [19, 35], y in [-8, 8], all z
    # slot SDF (positive inside slot region): inside when x >= 19 AND |y| <= 8
    slot = max(19.0 - x, abs(y) - 8.0)

    # Keyring hole: cylinder along Z, d=6, center (-25, 0)
    ring_r = ((x - RING_X) ** 2 + (y - RING_Y) ** 2) ** 0.5 - 3.0
    ring = max(ring_r, abs(z - 3.0) - 3.0)

    # Subtract both cutouts
    s = cmb.fz_and_chamfer(0.15, body, -slot)
    s = cmb.fz_and_chamfer(0.15, s, -ring)

    return 1 if s < 0 else 0

render_and_save(field, "out.stl", 0.5)
