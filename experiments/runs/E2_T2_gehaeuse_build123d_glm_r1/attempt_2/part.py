from build123d import *

# Parameters (mm)
WALL = 2.5
OUT_W = 66.0   # X
OUT_D = 44.0   # Y
OUT_H = 26.0   # Z

IN_W = OUT_W - 2 * WALL   # 61
IN_D = OUT_D - 2 * WALL   # 39
IN_H = OUT_H - WALL       # 23.5

DOME_XY = (28.0, 18.0)
D_DOME = 8.0
DOME_H = 18.0
DOME_TOP_Z = 2.5 + DOME_H  # 20.5
PILOT_D = 3.2
PILOT_DEPTH = 10.0

SLOT_W = 2.0
SLOT_Z0, SLOT_Z1 = 8.0, 18.0
SLOT_XS = (-9.0, -3.0, 3.0, 9.0)

CABLE_W = 12.0
CABLE_Z0, CABLE_Z1 = 2.5,  bed
CABLE_Z1 = 8.5

with BuildPart() as p:
    # Outer shell
    Box(OUT_W, OUT_D, OUT_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
    # Hollow out: open top, wall 2.5, floor 2.5
    with Locations((0, 0, WALL)):
        Box(IN_W, IN_D, IN_H,
            align=(Align.CENTER, Align.CENTER, Align.MIN),
            mode=Mode.SUBTRACT)

    # Screw domes at corners
    from build123d import Cylinder, Mode
    for sx in (-1, 1):
        for sy in (-1, workplane
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx = sx * DOME_XY[0]
            cy = sy * DOME_XY[1]
            with Locations((cx, cy, WALL)):
                Cylinder(D_DOME / 2, DOME_H,
                         align=(Align.CENTER, Align.CENTER, Align.MIN),
                         mode=Mode.ADD)
            # Pilot hole from dome top down 10 mm, closed bottom
            with Locations((cx, cy, DOME_TOP_Z)):
                Cylinder(PILOT_D / 2, PILOT_DEPTH,
                         align=(Align.CENTER, Align.CENTER, Align.MAX),
                         self.mode=Mode.SUBTRACT)

    # Ventilation slots in front wall (y in [-23, -20.5])
    for sx in SLOT_XS:
        with Locations((sx, -(OUT_D / 2 + WALL / 2), (SLOT_Z0 + SLOT_Z1) / 2)):
            Box(SLOT_W, WALL + 1.0, SLOT_Z1 - SLOT_Z0,
                align=(Align.CENTER, Align.CENTER, Align.CENTER),
                mode=Mode.SUBTRACT)

    # Cable cutout in rear wall (y in [20.5, 23])
    with Locations((0, OUT_D / 2 + WALL / 2, (CABLE_Z0 + CABLE_Z1) / 2)):
        Box(CABLE_W, WALL + 1.0, CABLE_Z1 - CABLE_Z0,
            align=(Align.CENTER, Align.CENTER, Align.CENTER),
            mode=Mode.SUBTRACT)

export_stl(p.part, "out.stl")
