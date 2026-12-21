from numba import njit
from xyzcadrs import render_and_save
from fuzzyometry import bodies as fzb

# Parametric dimensions (mm)
PLATE_L = 70.0          # X overall
PLATE_W = 32.0          # Y overall
PLATE_H = 6.0           # Z thickness
CORNER_R = 5.0          # vertical outer corner radius in XY
CUTOUT_X0 = 19.0        # bottle opener cutout start in +X
CUTOUT_Y_HALF = 8.0     # cutout half width in Y
RING_X = -25.0          # keyring hole center X
RING_Y = 0.0            # keyring hole center Y
RING_D = 6.0            # keyring hole diameter
RES_MM = 0.4            # STL sampling resolution

HALF_L = PLATE_L / 2.0
HALF_W = PLATE_W / 2.0
INNER_HALF_L = HALF_L - CORNER_R
INNER_HALF_W = HALF_W - CORNER_R
CUTOUT_X1_EXT = HALF_L + 1.0
CUTOUT_Z_HALF = PLATE_H / 2.0 + 1.0
RING_R = RING_D / 2.0

@njit
def field(p):
    x, y, z, params = p

    # Bounding-box guard
    if (x < -(HALF_L + 1.0) or x > (HALF_L + 1.0) or
        y < -(HALF_W + 1.0) or y > (HALF_W + 1.0) or
        z < -1.0 or z > PLATE_H + 1.0):
        return 0

    zc = z - PLATE_H / 2.0
    zslab = abs(zc) - PLATE_H / 2.0

    # Rounded rectangle in XY: union of two central rectangles and four corner cylinders
    b1 = fzb.fz_cuboid((x, y, zc), (2.0 * INNER_HALF_L, PLATE_W, PLATE_H), 0.0)
    b2 = fzb.fz_cuboid((x, y, zc), (PLATE_L, 2.0 * INNER_HALF_W, PLATE_H), 0.0)
    body = b1 if b1 < b2 else b2

    c = fzb.fz_circle((x - INNER_HALF_L, y - INNER_HALF_W), CORNER_R)
    c3 = c if c > zslab else zslab
    if c3 < body:
        body = c3

    c = fzb.fz_circle((x - INNER_HALF_L, y + INNER_HALF_W), CORNER_R)
    c3 = c if c > zslab else zslab
    if c3 < body:
        body = c3

    c = fzb.fz_circle((x + INNER_HALF_L, y - INNER_HALF_W), CORNER_R)
    c3 = c if c > zslab else zslab
    if c3 < body:
        body = c3

    c = fzb.fz_circle((x + INNER_HALF_L, y + INNER_HALF_W), CORNER_R)
    c3 = c if c > zslab else zslab
    if c3 < body:
        body = c3

    # Bottle opener cutout, open to +X, through full Z
    hx = CUTOUT_X0 - x
    hx2 = x - CUTOUT_X1_EXT
    if hx2 > hx:
        hx = hx2
    hy = abs(y) - CUTOUT_Y_HALF
    hz = abs(zc) - CUTOUT_Z_HALF
    hole1 = hx if hx > hy else hy
    if hz > hole1:
        hole1 = hz

    # Keyring hole through Z
    dx = x - RING_X
    dy = y - RING_Y
    rr = (dx * dx + dy * dy) ** 0.5 - RING_R
    hole2 = rr if rr > hz else hz

    # Subtraction: max(body, -hole1, -hole2)
    s = body
    if -hole1 > s:
        s = -hole1
    if -hole2 > s:
        s = -hole2

    return 1 if s < 0.0 else 0

if __name__ == "__main__":
    render_and_save(field, "out.stl", RES_MM)
