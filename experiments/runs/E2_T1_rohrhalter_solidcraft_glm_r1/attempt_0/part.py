import os
import solidcraft as sc

# Parameters (mm)
PLATE_L = 40.0        # X
PLATE_W = 30.0        # Y
PLATE_H = 4.0         # Z
PLATE_X0 = -20.0
PLATE_Y0 = -15.0

RING_OUTER_R = 15.0
RING_INNER_R = 10.0
RING_LEN = 16.0       # along Y
RING_CX = 0.0
RING_CZ = 18.0
RING_OVERLAP = 1.0    # ring dips 1 mm into plate (lowest point z=3)

HOLE_D = 4.5
HOLE_X = 15.0
HOLE_Y = 0.0

with sc.session() as d:
    # Base plate: 40 x 30 x 4, corner at (-20, -15, 0)
    d.cmd.solid.box(
        length=PLATE_L,
        width=PLATE_W,
        height=PLATE_H,
        corner=[PLATE_X0, PLATE_Y0, 0.0],
        body_name="Part",
    )

    # Ring outer cylinder: axis along Y, centre (x=0, z=18), y in [-8, 8]
    # base = centre of bottom face (at y=-8), axis "Y"
    d.cmd.solid.cylinder(
        radius=RING_OUTER_R,
        height=RING_LEN,
        base=[RING_CX, -RING_LEN / 2.0, RING_CZ],
        axis="Y",
        operation="join",
        targets=["Part"],
    )

    # Ring bore: cut inner cylinder, same axis, through full ring length
    d.cmd.solid.cylinder(
        radius=RING_INNER_R,
        height=RING_LEN + 2.0,
        base=[RING_CX, -(RING_LEN + 2.0) / 2.0, RING_CZ],
        axis="Y",
        operation="cut",
        targets=["Part"],
    )

    # Mounting holes: through the plate along Z at (±15, 0)
    d.cmd.solid.hole(
        position=[HOLE_X, HOLE_Y, PLATE_H],
        diameter=HOLE_D,
        targets=["Part"],
    )
    d.cmd.solid.hole(
        position=[-HOLE_X, HOLE_Y, PLATE_H],
        diameter=HOLE_D,
        targets=["Part"],
    )

    d.call("file.export", path=os.path.abspath("out.stl"), format="stl")
