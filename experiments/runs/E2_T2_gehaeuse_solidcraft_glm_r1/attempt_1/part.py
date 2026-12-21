import os
import solidcraft as sc

# ---------------- Parameters (mm) ----------------
OUTER_X = 66.0
OUTER_Y = 46.0
OUTER_Z = 26.0
WALL = 2.5
FLOOR = 2.5

INNER_X = OUTER_X - 2 * WALL   # 61.0
INNER_Y = OUTER_Y - 2 * WALL   # 41.0

DOME_R = 4.0
DOME_CX = 28.0
DOME_CY = 18.0
DOME_Z0 = FLOOR                # 2.5
DOME_Z1 = 20.5
DOME_H = DOME_Z1 - DOME_Z0     # 18.0

PILOT_D = 3.2
PILOT_DEPTH = 10.0

SLOT_W = 2.0
SLOT_Z0 = 8.0
SLOT_Z1 = 18.0
SLOT_XS = [-9.0, -3.0, 3.0, 9.0]

CABLE_W = 12.0
CABLE_Z0 = FLOOR               # 2.5
CABLE_Z1 = 8.5

with sc.session() as d:
    # Outer box: x in [-33,33], y in [-23,23], z in [0,26]
    d.cmd.solid.box(
        length=OUTER_X,
        width=OUTER_Y,
        height=OUTER_Z,
        corner=[-OUTER_X / 2.0, -OUTER_Y / 2.0, 0.0],
        body_name="Part",
    )

    # Inner cavity: open at top (+Z), walls 2.5, floor 2.5
    # Cut box from z=2.5 up to exactly the top face z=26
    d.cmd.solid.box(
        length=INNER_X,
        width=INNER_Y,
        height=OUTER_Z - FLOOR,   # 23.5 -> top at z=26
        corner=[-INNER_X / 2.0, -INNER_Y / 2.0, FLOOR],
        body_name="Cavity",
    )
    d.cmd.solid.combine(target="Part", tools=["Cavity"], operation="cut")

    # Four screw domes at corners (x=+-28, y=+-18), z 2.5..20.5
    for sx in (1.0, -1.0):
        for sy in (1.0, -1.0):
            d.cmd.solid.cylinder(
                radius=DOME_R,
                height=DOME_H,
                base=[sx * DOME_CX, sy * DOME_CY, DOME_Z0],
                axis="Z",
                operation="join",
                targets=["Part"],
            )

    # Pilot holes (blind) in each dome top: dia 3.2, 10 mm deep from z=20.5
    for sx in (1.0, -1.0):
        for solidcraft_hole in (1.0, -1.0):
            pass
    for sx in (1.0, -1.0):
        for sy in (1.0, -1.0):
            d.cmd.solid.hole(
                position=[sx * DOME_CX, sy * DOME_CY, DOME_Z1],
                diameter=PILOT_D,
                depth=PILOT_DEPTH,
                type="simple",
                targets=["Part"],
            )

    # Four vertical ventilation slots in front wall (y in [-23,-20.5])
    # Cut cylinders along Y axis, radius 1.0 -> width 2 mm in X, height 10 mm in Z
    for x in SLOT_XS:
        d.cmd.solid.cylinder(
            radius=SLOT_W / 2.0,
            height=WALL,
            base=[x, -OUTER_Y / 2.0, SLOT_Z0],
            axis="Y",
            operation="cut",
            targets=["Part"],
        )

    # Cable cutout in rear wall (y in [20.5,23]), x in [-6,6], z in [2.5,8.5]
    d.cmd.solid.box(
        length=CABLE_W,
        width=WALL,
        height=CABLE_Z1 - CABLE_Z0,
        corner=[-CABLE_W / 2.0, OUTER_Y / 2.0 - WALL, 0.0],
        body_name="CableCut",
    )
    d.cmd.solid.box(
        length=CABLE_W,
        width=WALL,
        height=CABLE_Z1 - CABLE_Z0,
        corner=[-CABLE_W / 2.0, OUTER_Y / 2.0 - WALL, CABLE_Z0],
        body_name="CableCut",
    )
    d.cmd.solid.combine(target="Part", tools=["CableCut"], operation="cut")

    d.cmd.measure(summary=True)
    d.call("file.export", path=os.path.abspath("out.stl"), format="stl")
