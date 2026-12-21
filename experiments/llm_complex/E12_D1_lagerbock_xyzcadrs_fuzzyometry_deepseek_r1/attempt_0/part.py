from numba import njit
from xyzcadrs import render_and_save
from fuzzyometry import bodies as fzb
from fuzzyometry import combinations as cmb

# --- Parameters (mm) ---
BASE_X = 80.0
BASE_Y = 40.0
BASE_Z = 8.0

BLOCK_X = 30.0
BLOCK_Y = 36.0
BLOCK_Z = 32.0

CROSS_HOLE_R = 10.0
CROSS_HOLE_Z = 26.0
CROSS_HOLE_HALF_Y = 19.0

RIB_X = 12.0
RIB_Y = 8.0
RIB_Z = 18.0
RIB_CENTER_X = 21.0  # right rib center; left is -21

MOUNT_X = 28.0
MOUNT_R = 3.5
MOUNT_Z_CENTER = BASE_Z / 2.0
MOUNT_HALF_Z = BASE_Z / 2.0

RES_MM = 0.4


@njit
def field(p):
    x, y, z, params = p

    # Bounding-box guard
    if x < -42.0 or x > 42.0 or y < -22.0 or y > 22.0 or z < -1.0 or z > 41.0:
        return 0

    # Base plate: x in [-40,40], y in [-20,20], z in [0,8]
    base = fzb.fz_cuboid(
        (x, y, z - BASE_Z / 2.0),
        (BASE_X, BASE_Y, BASE_Z),
        0.0
    )

    # Bearing block: x in [-15,15], y in [-18,18], z in [8,40]
    block = fzb.fz_cuboid(
        (x, y, z - (BASE_Z + BLOCK_Z / 2.0)),
        (BLOCK_X, BLOCK_Y, BLOCK_Z),
        0.0
    )

    # Reinforcement ribs:
    # right: x in [15,27], y in [-4,4], z in [8,26]
    # left:  x in [-27,-15], y in [-4,4], z in [8,26]
    rib_z_center = BASE_Z + RIB_Z / 2.0
    rib_right = fzb.fz_cuboid(
        (x - RIB_CENTER_X, y, z - rib_z_center),
        (RIB_X, RIB_Y, RIB_Z),
        0.0
    )
    rib_left = fzb.fz_cuboid(
        (x + RIB_CENTER_X, y, z - rib_z_center),
        (RIB_X, RIB_Y, RIB_Z),
        0.0
    )

    # Union of all solid additions
    body = min(base, block, rib_right, rib_left)

    # Cross hole along Y: radius 10, axis through x=0, z=26
    cross_radial = (x * x + (z - CROSS_HOLE_Z) ** 2) ** 0.5 - CROSS_HOLE_R
    cross_axial = abs(y) - CROSS_HOLE_HALF_Y
    cross_hole = max(cross_radial, cross_axial)
    body = max(body, -cross_hole)

    # Mounting holes along Z: diameter 7 at x=+28 and x=-28, y=0, through base
    hole_r_radial = ((x - MOUNT_X) ** 2 + y * y) ** 0.5 - MOUNT_R
    hole_r_axial = abs(z - MOUNT_Z_CENTER) - MOUNT_HALF_Z
    hole_right = max(hole_r_radial, hole_r_axial)

    hole_l_radial = ((x + MOUNT_X) ** 2 + y * y) ** 0.5 - MOUNT_R
    hole_l_axial = abs(z - MOUNT_Z_CENTER) - MOUNT_HALF_Z
    hole_left = max(hole_l_radial, hole_l_axial)

    body = max(body, -hole_right, -hole_left)

    return 1 if body < 0.0 else 0


if __name__ == "__main__":
    render_and_save(field, "out.stl", RES_MM)
