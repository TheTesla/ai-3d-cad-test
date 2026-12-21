from numba import njit
from xyzcadrs import render_and_save

# Parameters (mm)
PLATE_X = 80.0
PLATE_Y = 40.0
PLATE_Z = 8.0

BLOCK_X = 30.0
BLOCK_Y = 36.0
BLOCK_Z = 32.0
BLOCK_Z0 = 8.0
BLOCK_Z1 = BLOCK_Z0 + BLOCK_Z0 + BLOCK_Z0 + BLOCK_Z0  # 8+32 = 40

HOLE_R = 10.0
HOLE_X = 0.0
HOLE_Z = 26.0
HOLE_Y0 = -19.0
HOLE_Y1 = 19.0

RIB_X0 = 15.0
RIB_X1 = 27.0
RIB_Y = 4.0
RIB_Z0 = 8.0
RIB_Z1 = 26.0

MOUNT_R = 3.5
MOUNT_X = 28.0
MOUNT_Y = 0.0


@njit
def field(p):
    x, y, z, params = p

    # Bounding box guard (whole part: x [-40,40], y [-20,20], z [0,40])
    if x < -40.0 or x > 40.0:
        return 0
    if y < -20.0 or y > 20.0:
        return 0
    if z < 0.0 or z > 40.0:
        return 0

    # 1) Base plate: 80 x 40 x 8, x in [-40,40], y in [-20,20], z in [0,8]
    plate = (abs(x) <= 40.0) and (abs(y) <= 20.0) and (0.0 <= z <= 8.0)

    # 2) Bearing block: 30 x 36 x 32, x in [-15,15], y in [-18,18], z in [8,40]
    block = (abs(x) <= 15.0) and (abs(y) <= 18.0) and (8.0 <= z <= 40.0)

    # 4) Reinforcement ribs: 12 x 8 x 18, x in [15,27] and [-27,-15], y in [-4,4], z in [8,26]
    rib_right = (15.0 <= x <= 27.0) and (abs(y) <= 4.0) and (8.0 <= z <= 26.0)
    rib_left = (-27.0 <= x <= -15.0) and (abs(y) <= 4.0) and (8.0 <= z <= 26.0)

    solid = plate or block or rib_right or rib_left

    # 3) Cross bore: cylinder along Y, radius 10, axis at x=0, z=26, y in [-19,19]
    bore = ((x - 0.0) ** 2 + (z - 26.0) ** 2) < (10.0 * 10.0) and (-19.0 <= y <= 19.0)

    # 5) Mounting holes: through holes along Z, diameter 7, at (28,0) and (-28,0), z in [0,8]
    mount_right = ((x - 28.0) ** 2 + (y - 0.0) ** 2) < (3.5 * 3.5) and (0.0 <= z <= 8.0)
    mount_left = ((x + 28.0) ** 2 + (y - 0.0) ** 2) < (3.5 * 3.5) and (0.0 <= z <= 8.0)

    result = solid and not bore and not mount_right and not mount_left

    return 1 if result else 0


render_and_save(field, "out.stl", 0.5)
