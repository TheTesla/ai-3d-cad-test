from build123d import *

# Parameters (mm)
LENGTH = 70.0        # X extent
WIDTH = 32.0         # Y extent
THICKNESS = 6.0      # Z extent
CORNER_R = 5.0       # corner fillet radius
OPENER_X0 = 19.0     # opener cutout start (open to +X)
OPENER_Y = 8.0       # opener cutout half-width in Y
HOLE_D = 6.0         # keyring hole diameter
HOLE_X = -25.0
HOLE_Y = 0.0

# Body: plate centered in X/Y, base on z=0
with BuildPart() as p:
    Box(LENGTH, WIDTH, THICKNESS,
        align=(Align.CENTER, Align.CENTER, Align.MIN))

    # Round the four vertical corner edges (radius 5)
    corner_edges = [
        e for e in p.part.edges()
        if abs(e.center().Z - THICKNESS / 2) < 1e-6
        and abs(abs(e.center().X) - LENGTH / 2) < 1e-6
        and abs(abs(e.center().Y) - WIDTH / 2) < 1e-6
    ]
    fillet(corner_edges, CORNER_R)

    # Bottle opener cutout: through full thickness, open to +X
    # Rectangle spans x in [19, 35], y in [-8, 8]
    with BuildSketch(Plane.XY) as sk:
        with Locations(((OPENER_X0 + LENGTH / 2) / 2, 0)):
            Rectangle(LENGTH - OPENER_X0, 2 * OPENER_Y)
    extrude(amount=THICKNESS, mode=Mode.SUBTRACT)

    # Keyring through hole along Z
    with Locations((HOLE_X, HOLE_Y, THICKNESS)):
        Cylinder(HOLE_D / 2, THICKNESS,
                 align=(Align.CENTER, Align.CENTER, Align.MAX),
                 mode=Mode.SUBTRACT)

export_stl(p.part, "out.stl")
