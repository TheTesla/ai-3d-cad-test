from numba import njit
from xyzcadrs import render_and_save

# Parameters (mm)
L = 70.0          # body length along X
W = 32.0          # body width along Y
H = 6.0           # body height along Z
CORNER_R = 5.0    # corner fillet radius in XY plane
OPENER_X0 = 19.0  # opener cutout start (open to +X)
OPENER_YH = 8.0   # opener cutout half-width in Y
HOLE_D = 6.0      # keyring hole diameter
HOLE_X = -25.0    # keyring hole center X
HOLE_Y = 0.0      # keyring hole center Y

@njit
def field(p):
    x, y, z, params = p
    # bounding box guard
    if x < -35.0 or x > 35.0 or y < -16.0 or y > 16.0 or z < 0.0 or z > 6.0:
        return 0
    # base plate
    inside = -35.0 < x < 35.0 and -16.0 < y < 16.0 and 0.0 < z < 6.0
    if not inside:
        return 0
    # rounded corners: quarter-circle cut at four XY corners, radius 5
    dx = 35.0 - 5.0  # 30.0
    dy = 16.0 - 5.0  # 11.0
    if x > dx and y > dy:
        if (x - dx) ** 2 + (y - dy) ** 2 > 25.0:
            return 0
    if x < -dx and y > dy:
        if (x + dx) ** 2 + (y - dy) ** 2 > 25.0:
            return 0
    if x > dx and y < -dy:
        if (x - dx) ** 2 + (y + dy) ** 2 > 25.0:
            return 0
    if x < -dx and y < -dy:
        if (x + dx) ** 2 + (y + dy) ** 2 > 25.0:
            return 0
    # bottle opener cutout: through full thickness, open to +X
    if x > 19.0 and -8.0 < y < 8.0:
        return 0
    # keyring hole: through hole along Z, diameter 6 at (-25, 0)
    if (x + 25.0) ** 2 + (y - 0.0) ** 2 < 9.0:
        return 0
    return 1

render_and_save(field, "out.stl", 0.4)
