# part.py
# Elektronik-Gehaeuseunterteil (T2_gehaeuse)
# xyzcadrs 0.4.1 + fuzzyometry 0.0.11
# Run: .venv/bin/python part.py   -> writes out.stl

from numba import njit
from xyzcadrs import render_and_save
from fuzzyometry import bodies as fzb
from fuzzyometry import combinations as cmb

# ------------------------ parameters (mm) ------------------------
OUT_X = 66.0
OUT_Y = 46.0
OUT_Z = 26.0
WALL = 2.5
FLOOR = 2.5
IN_X = OUT_X - 2.0 * WALL          # 61.0
IN_Y = OUT_Y - 2.0 * WALL          # 41.0

# screw domes
DOME_CX = 28.0
DOME_CY = 18.0
DOME_D = 8.0
DOME_R = 0.5 * DOME_D              # 4.0
DOME_TOP = 20.5
DOME_EMBED_BOT = 2.0               # slightly into floor for a robust union
DOME_ZC = 0.5 * (DOME_EMBED_BOT + DOME_TOP)
DOME_HH = 0.5 * (DOME_TOP - DOME_EMBED_BOT)

# pilot (blind) holes
PILOT_D = 3.2
PILOT_R = 0.5 * PILOT_D            # 1.6
PILOT_DEPTH = 10.0
PILOT_BOT = DOME_TOP - PILOT_DEPTH # 10.5
PILOT_TOP_EXT = DOME_TOP + 1.5     # 22.0 (open end above dome top)
PILOT_ZC = 0.5 * (PILOT_BOT + PILOT_TOP_EXT)
PILOT_HH = 0.5 * (PILOT_TOP_EXT - PILOT_BOT)

# vent slots (front wall, y negative)
SLOT_W = 2.0
SLOT_Z0 = 8.0
SLOT_Z1 = 18.0
SLOT_ZC = 0.5 * (SLOT_Z0 + SLOT_Z1)
SLOT_HH = 0.5 * (SLOT_Z1 - SLOT_Z0)
SLOT_X0 = -9.0
SLOT_PITCH = 6.0                   # centers -9, -3, 3, 9
SLOT_YC = -21.25
SLOT_YSIZE = 4.5                   # y -23.5 .. -19.0 (cuts wall -23 .. -20.5)

# cable cutout (back wall, y positive)
CABLE_W = 12.0
CABLE_Z0 = 2.5
CABLE_Z1 = 8.5
CABLE_ZC = 0.5 * (CABLE_Z0 + CABLE_Z1)
CABLE_HH = 0.5 * (CABLE_Z1 - CABLE_Z0)
CABLE_YC = 21.5
CABLE_YSIZE = 4.0                  # y 19.5 .. 23.5

# guard / render
RES_MM = 0.4


@njit
def field(p):
    x, y, z, params = p

    # bounding guard -> air outside the region of interest
    if (x < -34.0) or (x > 34.0) or (y < -24.0) or (y > 24.0) or (z < -1.0) or (z > 27.5):
        return 0

    # outer block: 66 x 46 x 26, x in [-33,33], y in [-23,23], z in [0,26]
    outer = fzb.fz_cuboid((x, y, z - 0.5 * OUT_Z), (OUT_X, OUT_Y, OUT_Z), 0.0)

    # inner cavity: open towards +Z, floor thickness 2.5
    cav_z0 = FLOOR
    cav_z1 = OUT_Z + 2.0
    cav = fzb.fz_cuboid((x, y, z - 0.5 * (cav_z0 + cav_z1)),
                        (IN_X, IN_Y, cav_z1 - cav_z0), 0.0)

    # shell = outer \ cavity
    body = max(outer, -cav)

    # four screw domes (OD 8, z 2.5..20.5) + blind pilot holes (D 3.2, depth 10)
    for i in range(4):
        if i < 2:
            cx = DOME_CX
        else:
            cx = -DOME_CX
        if (i % 2) == 0:
            cy = DOME_CY
        else:
            cy = -DOME_CY

        dome = max(fzb.fz_circle((x - cx, y - cy), DOME_R),
                   abs(z - DOME_ZC) - DOME_HH)
        body = min(body, dome)

        pilot = max(fzb.fz_circle((x - cx, y - cy), PILOT_R),
                    abs(z - PILOT_ZC) - PILOT_HH)
        body = max(body, -pilot)

    # four vertical vent slots through the front wall
    for i in range(4):
        sx = SLOT_X0 + SLOT_PITCH * i
        slot = fzb.fz_cuboid((x - sx, y - SLOT_YC, z - SLOT_ZC),
                             (SLOT_W, SLOT_YSIZE, SLOT_Z1 - SLOT_Z0), 0.0)
        body = max(body, -slot)

    # cable cutout through the back wall: x in [-6,6], z in [2.5,8.5]
    cable = fzb.fz_cuboid((x, y - CABLE_YC, z - CABLE_ZC),
                          (CABLE_W, CABLE_YSIZE, CABLE_Z1 - CABLE_Z0), 0.0)
    body = max(body, -cable)

    if body < 0.0:
        return 1
    return 0


if __name__ == "__main__":
    render_and_save(field, "out.stl", RES_MM)
