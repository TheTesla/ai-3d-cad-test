from numba import njit
from xyzcadrs import render_and_save

# Parameters (mm)
WALL = 2.5          # wall and floor thickness
LX = 66.0           # outer X size
LY = 46.0           # outer Y size
LZ = 26.0           # outer Z height
HX = LX / 2.0       # 33
HY = LY / 2.0       # 23
IX = HX - WALL      # 30.5 inner half X
IY = HY - WALL      # 20.5 inner half Y
FLOOR = WALL        # floor top at z = 2.5

DOME_CX = 28.0      # dome center |x|
DOME_CY = 18.0      # dome center |y|
DOME_R = 4.0        # dome outer radius (d=8)
DOME_Z0 = 2.5       # dome bottom
DOME_Z1 = 20.5      # dome top
HOLE_R = 1.6        # pilot hole radius (d=3.2)
HOLE_DEPTH = 10.0   # from dome top downward
HOLE_Z0 = DOME_Z1 - HOLE_DEPTH  # 10.5

SLOT_W = 2.0        # slot width in X
SLOT_H0 = 8.0       # slot z start
SLOT_H1 = 18.0      # slot z end
SLOT_XS = (-9.0, -3.0, 3.0, 9.0)

CABLE_X0 = -6.0     # cable cutout x range
CABLE_X1 = 6.0
CABLE_Z0 = 2.5      # from floor top
CABLE_Z1 = 8.5


@njit
def field(p):
    x, y, z, params = p
    # bounding guard
    if abs(x) > 34.0 or abs(y) > 24.0 or z < -0.5 or z > 27.0:
        return 0

    # Outer shell box: x [-33,33], y [-23,23], z [0,26]
    outer = (abs(x) < HX) and (abs(y) < HY) and (0.0 < z < LZ)

    # Inner cavity: x [-30.5,30.5], y [-20.5,20.5], z [2.5,26]
    inner = (abs(x) < IX) and (abs(y) < IY) and (FLOOR < z < LZ)

    body = outer and not inner

    # Screw domes at (±28, ±18), r=4, z [2.5,20.5]
    dome = 0
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx = sx * DOME_CX
            cy = sy * DOME_CY
            d2 = (x - cx) ** 2 + (y - cy) ** 2
            if d2 < DOME_R * DOME_R and DOME_Z0 < z < DOME_Z1:
                dome = 1
    # Pilot holes: d=3.2, z [10.5,20.5], centered in domes
    hole = 0
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx = sx * DOME_CX
            cy = sy * DOME_CY
            d2 = (x - cx) ** 2 + (y - cy) ** 2
            if d2 < HOLE_R * HOLE_R and HOLE_Z0 < z < DOME_Z1:
                hole = 1

    domes = dome and not hole
    body = body or domes

    # Ventilation slots in front wall (y in [-23,-20.5]), through Y
    # width 2 in X, z in [8,18], centered at x = -9,-3,3,9
    slot = 0
    for sx in SLOT_XS:
        if (abs(x - sx) < SLOT_W / 2.0) and (SLOT_H0 < z < SLOT_H1) and (y < -IY):
            slot = 1
    body = body and not slot

    # Cable cutout in rear wall (y in [20.5,23]), through Y
    # x in [-6,6], z in [2.5,8.5]
    cable = (CABLE_X0 < x < CABLE_X1) and (CABLE_Z0 < z < CABLE_Z1) and (y > IY)
    body = body and not cable

    return 1 if body else 0


render_and_save(field, "out.stl", 0.5)
