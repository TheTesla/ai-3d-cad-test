import os
import solidcraft as sc

# --- Parametrische Maße (mm) ---
PLATE_LENGTH_X = 40.0
PLATE_WIDTH_Y = 30.0
PLATE_HEIGHT_Z = 4.0
PLATE_X_MIN = -20.0
PLATE_Y_MIN = -15.0
PLATE_Z_MIN = 0.0

RING_OUTER_RADIUS = 15.0
RING_INNER_RADIUS = 10.0
RING_LENGTH_Y = 16.0
RING_Y_START = -8.0
RING_AXIS_Z = 18.0
RING_AXIS_X = 0.0
RING_CUT_EXTENSION = 2.0

HOLE_DIAMETER = 4.5
HOLE_X_POS = 15.0
HOLE_Y_POS = 0.0
HOLE_TOP_Z = 4.0

with sc.session() as d:
    # Grundplatte: 40 x 30 x 4 mm
    d.cmd.solid.box(
        length=PLATE_LENGTH_X,
        width=PLATE_WIDTH_Y,
        height=PLATE_HEIGHT_Z,
        corner=[PLATE_X_MIN, PLATE_Y_MIN, PLATE_Z_MIN],
        body_name="Part",
    )

    # Klemmring außen: Hohlzylinder-Außenkontur, Achse parallel Y
    d.cmd.solid.cylinder(
        radius=RING_OUTER_RADIUS,
        height=RING_LENGTH_Y,
        base=[RING_AXIS_X, RING_Y_START, RING_AXIS_Z],
        axis="Y",
        operation="join",
        targets=["Part"],
    )

    # Klemmring innen: Durchgangsbohrung r=10, länger als Ring für sauberen Schnitt
    d.cmd.solid.cylinder(
        radius=RING_INNER_RADIUS,
        height=RING_LENGTH_Y + 2.0 * RING_CUT_EXTENSION,
        base=[
            RING_AXIS_X,
            RING_Y_START - RING_CUT_EXTENSION,
            RING_AXIS_Z,
        ],
        axis="Y",
        operation="cut",
        targets=["Part"],
    )

    # Zwei Montagebohrungen durch die Grundplatte
    d.cmd.solid.hole(
        position=[HOLE_X_POS, HOLE_Y_POS, HOLE_TOP_Z],
        diameter=HOLE_DIAMETER,
        direction=[0.0, 0.0, -1.0],
        targets=["Part"],
    )
    d.cmd.solid.hole(
        position=[-HOLE_X_POS, HOLE_Y_POS, HOLE_TOP_Z],
        diameter=HOLE_DIAMETER,
        direction=[0.0, 0.0, -1.0],
        targets=["Part"],
    )

    # Export
    d.call("file.export", path=os.path.abspath("out.stl"), format="stl")
