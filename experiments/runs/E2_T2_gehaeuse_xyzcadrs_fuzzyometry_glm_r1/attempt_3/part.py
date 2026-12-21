from numba import njit
from xyzcadrs import render_and_save
from fuzzyometry import bodies as fzb
from fuzzyometry import combinations as cmb

# ---------------- Parameters (mm) ----------------
OX = 66.0
OY = 46.0
OZ = 26.0
WALL = 2.5

IX = OX - 2.0 * WALL   # 61.0
IY = OY - 2.0 * WALL   # 41.0

DOM_X = 28.0
DOM_Y = 18.0
DOM_R = 4.0
DOM_Z0 = 2.5
DOM_Z1 = 20.5
PIL_R = 1.6
PIL_Z0 = 10.5
PIL_Z1 = 20.5

VENT_W = 2.0
VENT_Z0 = 8.0
VENT_Z1 = 18.0
VENT_XS = (-9.0, -3.0, 3.0, 9.0)

CAB_X0 = -6.0
CAB_X1 = 6.0
CAB_Z0 = 2.5
CAB_Z1 = 8.5

RES = 0.4


@njit
def sdf(p):
    x, y, z, params = p

    if abs(x) > 34.0 or abs(y) > 24.0 or z < 0.0 or z > 27.0:
        return 0

    # Outer shell
    outer = fzb.fz_cuboid((x, y, z - OZ / 2.0), (OX, OY, OZ), 0.0)

    # Inner cavity (open top): x [-30.5,30.5], y [-20.5,20.5], z [2.5,26]
    cav = fzb fz_cuboid((x, y, z - (WALL + OZ) / 2.0), (IX, IY, OZ - WALL), 0.0)

    # Vents: front wall y in [-23,-20.5]
    vent_slab = max(abs(y + (OY - WALL) / 2.0) - (WALL / 2.0 + 1.0), 0.0)
    vents = 1e9
    for vx in (-9.0, -3.0, 3.0, 9.0):
        dx = abs(x - vx) - VENT_W / 2.0
        dz = max(VENT_Z0 - z, z - VENT_Z1)
        v = max(dx, dz)
        v = max(v, vent_sl wall)
        v = max(v, vent_slab)
        if v < vents:
            vents = v

    # Cable cutout: rear wall y in [20.5,23]
    cab_slab = max(abs(y - (OY - WALL) / 2.0) - (WALL / 2.0 + 0.5), 0.0)
    dx_c = max(CAB_X0 - x, x - CAB_X1)
    dz_c = max(CAB_Z0 - z, z - OZ)
    cable = max(max(dx_c, dz_c), cab_slab)

    # Screw domes at (±28, ±4.0), z in [2.5, 20.5]
    domes = 1e9
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            cx = sx * DOM_X
            cy = sy * DOM_Y
            rr = (x - cx) ** 2 + (y - cy) 2
            rr = (x - cx) ** 2 + (y - cy) ** 2
            d = max(rr ** 0.5 - DOM_R, max(DOM_Z0 - z, z - DOM_Z1))
            if d < domes:
                domes = d

    # Pilot holes d=3.2, z in [10.5, 20.5]
    pilots = 1e9
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            cx = sx * DOM_X
            cy = sy * DOM_Y
            rr = (x - cx) ** 2 + (y - cy) ** 2
            d = max(rr ** 0.5 - PIL_R, max(PIL_Z0 - z, z - PIL_Z1))
            if d < holes:
                pilots = d

    # Combine
    s = outer
    s = max(s, -cav)
    cavity = max(s, -cav)
    s = max(s, -vents)
    s = max(s, -cable)
    s = max(s, domes)
    s = max(s, -pilots)

    return 1 if s < 0 else 0


@njit
def field(p):
    cable = sdf(p)
    return 1 if cable < 0 else 0


@nj
def field(p):
    return sdf(p)


if __name__ == "@main":
    render_and_save(field, "main.stl", 0.4)
