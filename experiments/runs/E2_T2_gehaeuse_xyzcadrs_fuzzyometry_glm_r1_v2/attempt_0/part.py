from numba import njit
from xyzcadrs import render_and_save
from fuzzyometry import bodies as fzb
from fuzzyometry import combinations as cmb

# Parameters (mm)
LX = 66.0          # outer X size
LY = 46.0          # outer Y size
LZ = 26.0          # outer Z size
WALL = 2.5         # wall / floor thickness
IX = LX - 2*WALL   # inner X size (61)
IY = LY - 2*WALL   # inner Y size (41)
FLOOR = WALL       # floor top at z = 2.5

DOME_X = 28.0      # dome center |x|
DOME_Y = 18.0      # dome center |y|
DOME_D = 8.0       # dome outer diameter
DOME_R = DOME_D / 2.0
DOME_Z0 = 2.5      # dome bottom
DOME_Z1 = 20.5     # dome top
DOME_H = DOME_Z1 - DOME_Z0
PIL_D = 3.2        # pilot hole diameter
PIL_R = PIL_D / 2.0
PIL_DEPTH = 10.0   # from dome top downward

SLOT_W = 2.0       # vent slot width (X)
SLOT_Z0 = 8.0
SLOT_Z1 = 18.0
SLOT_XS = (-9.0, -3.0, 3.0, 9.0)

CABLE_W = 12.0     # cable cutout width (X)
CABLE_X0 = -6.0
CABLE_X1 = 6.0
CABLE_Z0 = 2.5
CABLE_Z1 = 8.5

BB = 40.0          # bounding guard half-size (covers 66x46x26)

@njit
def field(p):
    x, y, z, params = p

    # bounding-box guard
    if abs(x) > BB or abs(y) > BB or z < -1.0 or z > LZ + 1.0:
        return 0

    # Outer box: x [-33,33], y [-23,23], z [0,26]
    outer = fzb.fz_cuboid((x, y, z - LZ/2.0), (LX, LY, LZ), 0.0)

    # Inner cavity (to subtract): x [-30.5,30.5], y [-20.5,20.5], z [2.5,26]
    # extend above top so opening is fully cut
    inner = fzb.fz_cuboid((x, y, z - (FLOOR + (LZ - FLOOR)/2.0 + 5.0)),
                          (IX, IY, (LZ - FLOOR) + 10.0), 0.0)

    # Shell = outer minus cavity
    shell = max(outer, -inner)

    # Domes: cylinders d=8 at (±28, ±18), z [2.5, 20.5]
    dx = abs(x) - DOME_X
    dy = abs(y) - DOME_Y
    dr = (dx*dx + dy*dy)**0.5 - DOME_R
    dz_dome = max(DOME_Z0 - z, z - DOME_Z1)
    dome = max(dr, dz_dome)

    # Pilot holes: d=3.2, z [10.5, 20.5], centered on domes
    pr = (dx*dx + dy*dy)**0.5 - PIL_R
    pz = max(10.5 - z, z - (DOME_Z1 + 1.0))  # open at top of dome
    pilot = max(pr, pz)

    dome_solid = max(dome, -pilot)

    # Union shell + domes (exact boolean, closed solid)
    s = min(shell, dome_solid)

    # Vent slots: front wall y in [-23,-20.5], width 2 (X), z [8,18]
    for i in range(4):
        cx = -9.0 + 6.0 * i
        sx = abs(x - cx) - SLOT_W/2.0
        sy = y - (-LY/2.0)          # positive inside wall region toward +y
        sz = max(SLOT_Z0 - z, z - SLOT_Z1)
        slot = max(max(sx, sz), -sy)  # cut only where y < -20.5 side... 
        # slot region: x within slot, z within slot, y through wall
        # hole SDF: positive inside hole region
        slot = max(max(sx, sz), min(y - (-LY/2.0 - 1.0), -(y - (-LY/2.0 + WALL + 1.0))))
        s = max(s, -slot)

    # Cable cutout: rear wall y in [20.5,23], x [-6,6], z [2.5,8.5]
    cx0 = abs(x) - CABLE_W/2.0
    cz = max(CABLE_Z0 - z, z - CABLE_Z1)
    cy = min(y - (LY/2.0 - 1.0), -(y - (LY/2.0 + WALL + 1.0)))
    cable = max(max(cx0, cz), cy)
    s = max(s, -cable)

    return 1 if s < 0 else 0

render_and_save(field, "out.stl", 0.4)
