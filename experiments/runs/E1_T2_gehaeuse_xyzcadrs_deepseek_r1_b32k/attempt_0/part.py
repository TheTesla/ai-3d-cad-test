from numba import njit
from xyzcadrs import render_and_save

# --- Parameter (mm) ---
HALF_X = 33.0
HALF_Y = 23.0
HEIGHT = 26.0
WALL = 2.5
INNER_HALF_X = 30.5
INNER_HALF_Y = 20.5
FLOOR_Z = 2.5

DOME_X = 28.0
DOME_Y = 18.0
DOME_R = 4.0
DOME_Z_TOP = 20.5
DOME_Z_BOTTOM_OVERLAP = 2.0  # overlap into floor for a robust union

PILOT_R = 1.6
PILOT_Z_BOTTOM = 10.5

VENT_Z0 = 8.0
VENT_Z1 = 18.0
VENT_HALF_WIDTH = 1.0

CABLE_HALF_X = 6.0
CABLE_Z0 = 2.5
CABLE_Z1 = 8.5

RES_MM = 0.5


@njit
def field(p):
    x, y, z, params = p

    # Bounding-box guard
    if x < -HALF_X or x > HALF_X or y < -HALF_Y or y > HALF_Y or z < 0.0 or z > HEIGHT:
        return 0

    # Outer box minus open-top inner cavity = shell with floor and four walls
    outer = (abs(x) < HALF_X) and (abs(y) < HALF_Y) and (z >= 0.0) and (z < HEIGHT)
    cavity = (abs(x) < INNER_HALF_X) and (abs(y) < INNER_HALF_Y) and (z > FLOOR_Z)
    shell = outer and not cavity

    # Four screw domes
    dome = False
    if z > DOME_Z_BOTTOM_OVERLAP and z < DOME_Z_TOP:
        r2d = DOME_R * DOME_R
        dome = (
            ((x - DOME_X) ** 2 + (y - DOME_Y) ** 2 < r2d)
            or ((x + DOME_X) ** 2 + (y - DOME_Y) ** 2 < r2d)
            or ((x - DOME_X) ** 2 + (y + DOME_Y) ** 2 < r2d)
            or ((x + DOME_X) ** 2 + (y + DOME_Y) ** 2 < r2d)
        )

    solid = shell or dome

    # Pilot holes: d=3.2, from dome top z=20.5 down 10 mm to z=10.5
    pilot = False
    if z > PILOT_Z_BOTTOM:
        r2p = PILOT_R * PILOT_R
        pilot = (
            ((x - DOME_X) ** 2 + (y - DOME_Y) ** 2 < r2p)
            or ((x + DOME_X) ** 2 + (y - DOME_Y) ** 2 < r2p)
            or ((x - DOME_X) ** 2 + (y + DOME_Y) ** 2 < r2p)
            or ((x + DOME_X) ** 2 + (y + DOME_Y) ** 2 < r2p)
        )

    # Four vertical ventilation slots through front wall y in [-23, -20.5]
    vent = False
    if (z > VENT_Z0) and (z < VENT_Z1) and (y > -HALF_Y) and (y < -INNER_HALF_Y):
        vent = (
            (abs(x + 9.0) < VENT_HALF_WIDTH)
            or (abs(x + 3.0) < VENT_HALF_WIDTH)
            or (abs(x - 3.0) < VENT_HALF_WIDTH)
            or (abs(x - 9.0) < VENT_HALF_WIDTH)
        )

    # Cable cutout through rear wall y in [20.5, 23]
    cable = (
        (abs(x) < CABLE_HALF_X)
        and (y > INNER_HALF_Y)
        and (y < HALF_Y)
        and (z > CABLE_Z0)
        and (z < CABLE_Z1)
    )

    if solid and not (pilot or vent or cable):
        return 1
    return 0


if __name__ == "__main__":
    render_and_save(field, "out.stl", RES_MM)
