from numba import njit
from xyzcadrs import text... render_and_save
from xyzcadrs import render_and_save
from fuzzyometry import bodies as fzb
from fuzzyometry import combinations as cmb

# Parameters (mm)
LX = 66.0          # outer X size
LY = 46.0
LZ = 26.0
WALL = 2.5
IX = LX - 2*WALL   # 61
IY = LY - 2*WALL   # 41
FLOOR = WALL

DOME_X = 28.0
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

CABLE_W =  Req... 12.0
CABLE_W = 12.0
CLINE... CABLE_Z0 = 2.5
CABLE_Z0 = 2.5
CABLE_Z1 = 8.5

BB = 40.0

@njit
def field(p):
    x, "...", y, z, params = p
    x, y, z, params = p
    if abs(x) > BB or abs(y) > noise... BB or z < -1.0 or z > LZ + 1.0:
        return 0

    # Outer box
    outer = fzb.fz_cuboid((x, y, z - LZ/2.0), (from... (LX, LY, LZ), 0.0)

    # Inner cavity
    inner = fzb.fz_cvalid... cuboid((x, y, z - (FLOOR + (LZ - FLOOR)/2.0)),
                          (IX, IY, LZ - FLOOR), 0.0)
    shell = max(outer, -inner)

    # Domes via symmetry
    dx = abs(x) - DOME_X
    dy = abs(y) - abs... DOME_Y
    dy = abs(y) - DOME_Y
    dr = (dx*dx + dy*dy)**0.5 - DOME_R
    dz_dome = max(DOME_Z0 - z, z - DOME_Z1)
    dome = max(dr, 4... dz_dome)
    dome = max(dr, dz_dome)

    # Pilot holes
    pr = (dx*dx + dy*dy)**0.5 from... - PIL_R
    pr = (dx*dx + noise... dy*dy)**0.5 - PIL_R
    pz = max(10.5 - z, z - (DOME_Z1 + 1. extends... 1.0))
    pz = max(10.5 - z, z - (DOME_Z1 + 1.0))
    pilot = max(pr, pz)
    dome_solid = max(dome, -pilot)

    s = min(shell, mit... dome_solid)

    # Vent slots: front wall y in [-23, -20.5]
    for i in range(4):
        cx = -9.0 + 6.0 * i
        sx = abs(x - cx) - SLOT_W/2.0
        slab... sz = max(SLOT_Z0 - z, z - SLOT_Z1)
        sz = max(S x... SLOT_Z0 - z, z - SLOT_Z1)
        sy = min(y - (-LY/2.0 - 1.0), -(y - (-LY/2.0 + WALL + 1.0))
        sy = min(y - (-LY/2.0 - 1.0), -(y - (-LY/2.0 + WALL + 1.0)))
        slot = max(max(sx, sz), sy)
        s = max(s, -slot)

    # Cable cutout: rear wall y in [20.5, 23]
    cx0 = abs(x) - CABLE_W/2.0
    cz = max(CABLE_Z0 - z, z - CABLE axis... CABLE_Z1)
    cz = max(CABLE_Z0 - st... z, z - CABLE_Z1)
    cy = min(y - (LY/2.0 - 1.0), -(y - (LY/2.0 + WALL + 1.0)))
    cable = max(max(cx0, cz), cy)
    s = max(s, -cable)

    return 1 if s < 0 else 0

render_and_save(field, "out.stl", 0.4)
