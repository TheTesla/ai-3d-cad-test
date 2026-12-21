from numba import njit
from xyzcadrs import render_and_save

# --- Parameter (alle Maße in mm) ---
PLATE_HX = 40.0
PLATE_HY = 20.0
PLATE_Z0 = 0.0
PLATE_Z1 = 8.0

BLOCK_HX = 15.0
BLOCK_HY = 18.0
BLOCK_Z0 = 8.0
BLOCK_Z1 = 40.0

RIB_X_IN = 15.0
RIB_X_OUT = 27.0
RIB_HY = 4.0
RIB_Z0 = 8.0
RIB_Z1 = 26.0

CROSS_HOLE_R = 10.0
CROSS_HOLE_Z = 26.0
CROSS_HOLE_Y_MIN = -19.0
CROSS_HOLE_Y_MAX = 19.0

MOUNT_HOLE_R = 3.5
MOUNT_HOLE_X = 28.0
MOUNT_Z0 = 0.0
MOUNT_Z1 = 8.0

RES_MM = 0.4


@njit
def field(p):
    x, y, z, params = p

    # Bounding-Box-Guard
    if abs(x) > PLATE_HX or abs(y) > PLATE_HY or z < PLATE_Z0 or z > BLOCK_Z1:
        return 0

    # Grundplatte 80 x 40 x 8, z in [0, 8]
    base = (
        (abs(x) < PLATE_HX)
        and (abs(y) < PLATE_HY)
        and (z >= PLATE_Z0)
        and (z < PLATE_Z1)
    )

    # Lagerblock 30 x 36 x 32, x in [-15, 15], y in [-18, 18], z in [8, 40]
    block = (
        (abs(x) <= BLOCK_HX)
        and (abs(y) <= BLOCK_HY)
        and (z >= BLOCK_Z0)
        and (z < BLOCK_Z1)
    )

    # Verstärkungsrippen rechts x in [15, 27] und links x in [-27, -15]
    rib_right = (
        (x >= RIB_X_IN)
        and (x <= RIB_X_OUT)
        and (abs(y) <= RIB_HY)
        and (z >= RIB_Z0)
        and (z < RIB_Z1)
    )
    rib_left = (
        (x >= -RIB_X_OUT)
        and (x <= -RIB_X_IN)
        and (abs(y) <= RIB_HY)
        and (z >= RIB_Z0)
        and (z < RIB_Z1)
    )

    solid = base or block or rib_right or rib_left

    # Querbohrung entlang Y, Radius 10, Achse durch x=0, z=26
    dz_cross = z - CROSS_HOLE_Z
    cross_hole = (
        ((x * x + dz_cross * dz_cross) < (CROSS_HOLE_R * CROSS_HOLE_R))
        and (y > CROSS_HOLE_Y_MIN)
        and (y < CROSS_HOLE_Y_MAX)
    )

    # Montagebohrungen entlang Z, Radius 3.5, bei (x=±28, y=0), durch Grundplatte
    dx_right = x - MOUNT_HOLE_X
    dx_left = x + MOUNT_HOLE_X
    mount_hole = (
        (
            ((dx_right * dx_right + y * y) < (MOUNT_HOLE_R * MOUNT_HOLE_R))
            or ((dx_left * dx_left + y * y) < (MOUNT_HOLE_R * MOUNT_HOLE_R))
        )
        and (z >= MOUNT_Z0)
        and (z < MOUNT_Z1)
    )

    return 1 if (solid and (not cross_hole) and (not mount_hole)) else 0


if __name__ == "__main__":
    render_and_save(field, "out.stl", RES_MM)
