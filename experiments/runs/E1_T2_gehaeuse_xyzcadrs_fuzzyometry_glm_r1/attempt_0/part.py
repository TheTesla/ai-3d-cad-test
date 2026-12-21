from numba import njit
from xyzcadrs import render_and_save
from fuzzyometry import bodies as fzb
from fuzzyometry import combinations as cmb

# ---------------- Parameters (mm) ----------------
# Outer box
OX = 66.0          # outer X size
OY = 46.0          # outer Y size
OZ = 26.0          # outer Z size
WALL = 2.5         # wall / bottom thickness

# Inner cavity
IX = OX - 2.0 * WALL   # 61.0
IY = OY - 2.0 * WALL   # 41.0

# Screw domes
DOM_X = 28.0        # dome center |x|
DOM_Y = 18.0        # dome center |y|
DOM_D = 8.0         # dome outer diameter
DOM_R = DOM_D / 2.0
DOM_Z0 = 2.5        # dome bottom
DOM_Z1 = 20.5       # dome top
DOM_H = DOM_Z1 - DOM_Z0
PIL_D = 3.2         # pilot hole diameter
PIL_R = PIL_D / 2.0
PIL_DEPTH = 10.0    # from dome top downward

# Vents (front wall, y in [-23, -20.5])
VENT_W = 2.0        # X width
VENT_Z0 = 8.0
VENT_Z1 = 18.0
VENT_XS = (-9.0, -3.0, 3.0, 9.0)

# Cable cutout (rear wall, y in [20.5, 23])
CAB_X0 = -6.0
CAB_X1 = 6.0
CAB_Z0 = 2.5
CAB_Z1 = 8.5

# Render
RES = 0.4


@njit
def sdf(p):
    x, y, z, params = p

    # Bounding-box guard (with margin for smooth blends)
    if abs(x) > 34.0 or abs(y) > 24.0 or z < -1.0 or z > 27.0:
        return 0

    # ---- Outer shell (solid box) ----
    outer = fzb.fz_cuboid((x, y, z - OZ / 2.0), (OX, OY, OZ), 0.0)

    # ---- Inner cavity (to be subtracted) ----
    # cavity: x in [-30.5,30.5], y in [-20.5,20.5], z in [2.5,26] (open top)
    cav = fzb.fz_cuboid((x, y, z - (WALL + OZ) / 2.0), (IX, IY, OZ - WALL), 0.0)

    # ---- Vents: through front wall (y in [-23,-20.5]) ----
    # slab covering front wall thickness, slightly oversized in y for clean cut
    vent_slab = max(abs(y + (OY - WALL) / 2.0) - (WALL / 2.0 + 1.0), 0.0)
    vents = 1e9
    for vx in (-9.0, -3.0, 3.0, 9.0):
        dx = abs(x - vx) - VENT_W / 2.0
        dz = max(VENT_Z0 - z, z - VENT_Z1)
        v = max(dx, dz)
        v = max(v, vent_slab)
        if v < vents:
            vents = v

    # ---- Cable cutout: rear wall (y in [20.5,23]) ----
    cab_slab = max(abs(y - (OY - WALL) / 2.0) - (WALL / 2.0 + 1.0), 0.0)
    dx_c = max(CAB_X0 - x, x - CAB_X1)
    dz_c = max(CAB_Z0 - z, z - CAB_Z1)
    cable = max(max(dx_c, dz_c), cab_slab)

    # ---- Screw domes: cylinders at (±28, ±18), z in [2.5, 20.5] ----
    # dome solid (union of 4 cylinders)
    domes = 1e9
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            cx = sx * DOM_X
            cy = sy * DOM_Y
            rr = (x - cx) ** 2 + (y - cy) ** 2
            d = max(rr ** 0.5 - DOM_R, max(DOM_Z0 - z, z - DOM_Z1))
            if d < domes:
                domes = d

    # ---- Pilot holes: d=3.2, z in [10.5, 20.5], centered in domes ----
    pilots = 1e9
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            cx = sx * DOM_X
            cy = sy * DOM_Y
            rr = (x - cx) ** 2 + (y - cy) ** 2
            d = max(rr ** 0.5 - PIL_R, max(DOM_Z1 - PIL_DEPTH - z, z - DOM_Z1))
            if d < pilots:
                pilots = d

    # ---- Combine ----
    # subtract cavity, vents, cable cutout, pilot holes from outer box
    s = outer
    s = max(s, -cav)
    s = max(s, -vents)
    s = max(s, -cable)
    # union domes, then subtract pilot holes
    s = max(s, domes)
    s = max(s, -pilots)

    return 1 if s < 0 else 0


@njit
def field(p):
    return sdf(p)


if __name__ == "__main__":
    render_and_save(field, "out.stl", RES)
