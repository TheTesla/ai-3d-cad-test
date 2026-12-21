from numba import njit
from xyzcadrs import render_and_save
from fuzzyometry import bodies as fzb
from fuzzyometry import combinations as cmb

# Parameters (mm)
PLATE_X = 80.0
PLATE_Y = 40.0
PLATE_Z = 8.0
BLOCK_X = 30.0
BLOCK_Y = 36.0
BLOCK_Z = 32.0
HOLE_R = 10.0
HOLE_CX = 0.0
HOLE_CZ = 26.0
RIB_X = 12.0
RIB_Y = 8.0
RIB_Z = 18.0
RIB_XC = 21.0  # center x of ribs: 15 + 12/2
MOUNT_D = 7.0
MOUNT_R = MOUNT_D / 2.0
MOUNT_X = 28.0
MOUNT_Y = 0.0

@njit
def field(p):
    x, y, z, params = p
    # bounding box guard
    if abs(x) > 45.0 or abs(y) > 25.0 or z < -1.0 or z > 45.0:
        return 0

    # 1) base plate: x [-40,40], y [-20,20], z [0,8]
    plate = fzb.fz_cuboid((x, y, z - PLATE_Z / 2.0),
                          (PLATE_X, PLATE_Y, PLATE_Z), 0.0)

    # 2) bearing block: x [-15,15], y [-18,18], z [8,40]
    block = fzb.fz_cuboid((x, y, z - (8.0 + BLOCK_Z / 2.0)),
                          (BLOCK_X, BLOCK_Y, BLOCK_Z), 0.0)

    # 4) ribs: x [15,27] and [-27,-15], y [-4,4], z [8,26]
    rib_r = fzb.fz_cuboid((x - RIB_XC, y, z - (8.0 + RIB_Z / 2.0)),
                          (RIB_X, RIB_Y, RIB_Z), 0.0)
    rib_l = fzb.fz_cuboid((x + RIB_XC, y, z - (8.0 + RIB_Z / 2.0)),
                          (RIB_X, RIB_Y, RIB_Z), 0.0)

    # union of solids (SDF negative inside -> union = min)
    body = min(plate, block)
    body = min(body, rib_r)
    body = min(body, rib_l)

    # 3) cross bore along Y: radius 10, axis x=0, z=26, through block
    bore = max((x - HOLE_CX) ** 2 + (z - HOLE_CZ) ** 2, 0.0) ** 0.5 - HOLE_R
    body = max(body, -bore)

    # 5) mounting holes along Z: d=7 at (x=28,y=0) and (x=-28,y=0), through plate
    mh_r = max((x - MOUNT_X) ** 2 + (y - MOUNT_Y) ** 2, 0.0) ** 0.5 - MOUNT_R
    mh_l = max((x + MOUNT_X) ** 2 + (y - MOUNT_Y) ** 2, 0.0) ** 0.5 - MOUNT_R
    body = max(body, -mh_r)
    body = max(body, -mh_l)

    return 1 if body < 0 else 0

render_and_save(field, "out.stl", 0.5)
