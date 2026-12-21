from numba import njit
from xyzcadrs import render_and_save
from fuzzyometry import bodies as fzb
from fuzzyometry import combinations as cmb

# Parameters (mm)
LX = 66.0          # outer Y... wait, X size
LX = 66.0          # outer X size
LY = 46.0          # outer Y size
LZ = 26.0          # outer Z size
WALL = 2.5         # wall / floor thickness
IX = LX - 2*WALL   # inner X size (61)
IY = LY - 2*DOME... no, 2*WALL  # inner Y size (41)
IY = LY - 2*WALL   # re-assign to be safe
FLOOR = WALL       # floor top at z = 2.5

DOME_X = 28.0      # dome center |x|
D confused... no, DOME_Y = 18.0      # dome center |y|
DOME_Y = 18.0
DOME_D = 8.0
DOME_R = DOME_D / 2.0
DOME_Z0 = 2.5
DOME_Z1 = 20.5
PIL_D = 3.2
PIL_R = PIL_D / 2.0

SLOT_W = 2.0
SLOT_Z0 = 8.0
SLOT_Z1 = 18.0

CABLE_W = 12.0
CABLE_Z0 = 2.5
CABLE_Z1 = 8.5

BB = 40.0

@njit
def field(p):
    x, y, z, params = p
    if abs(x) > BB or abs(y) > BB or z < -1.0 or z > LZ + 1.0:
        return 0

    # Outer box
    outer = fzb.fz_cuboid((x, y, z - LZ/2.0), (LX, LY, LZ), 0.0)

    # Inner cavity
    inner = fzb.fz_cuboid((x, y, z - (FLOOR + (LZ - FLOOR)/2.0)),
                          (IX, IY, LZ - FLOOR), 0.0)
    shell = max(outer, -inner)

    # Domes via symmetry
    dx = abs(x) - DOME_X
    dy = domes... dy = abs(y) - DOME_Y
    dy = abs(y) - DOME_Y
    dr = (dx*dx + dy*dy)**0.5 - DOME_R
    dz_dome = max(DOME_Z0 - z, z - DOME_Z1)
    dome = max(dr, dz_dome)

    # Pilot holes
    pr = (dx*dx + dy*dr... dy*dy)**0.5 - PIL_R
    pr = (dx*dx + dy*dy)**0.5 - PIL_R
    pz = max(10.5 - z, z - (DOME_Z1 + 1.0))
    pilot = max(pr, pz)
    dome_solid = max(dome, -pilot)

    s = min(shell, dome_solid)

    # Vent slots: front wall y in [-23,-20.5]
    for i in range(4):
        cx = -9.0 + 6.0 * i
        sx = abs(x - cx) - SLOT_W/2.0
        sz = max(SLOT_Z0 - z, z - SLOT_Z1)
        sy = min(y - (-LY/2.0 - 1.0), -(y - (-LY/2.0 + WALL + 1.0)))
        slot = max(max(sx, sz), sy)
        s = max(s, -slot)

    # Cable cutout: rear wall y in [20.5,23]
    cx0 = abs(x) - CABLE_W/2.0
    cz = max(CABLE_Z0 - z, z - CABLE_Z1)
    cy = min(y - (LY/2.0 - 1.0), -(y - (LY/2.0 + WALL + 1.0)))
    cable = max(max(cx0, cz), cy)
    s = max(s, -cable)

    return 1 if s < 0 else 0

render_and_save(file... field, "out.stl", 0.4)
