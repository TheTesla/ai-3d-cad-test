from build123d import *

# Parameters (mm)
PLATE_L = 40.0      # X
PLATE_W = 30.0      # Y
PLATE_H = 4.0       # Z
RING_R_OUT = 15.0
RING_R_IN = 10.0
RING_LEN = 16.0     # along Y
RING_CENTER_X = 0.0
RING_CENTER_Z = 18.0
HOLE_D = 4.5
HOLE_X = 15.0
HOLE_Y = 0.0

# Base plate: x in [-20,20], y in [-15,15], z in [0,4]
with BuildPart() as p:
    Box(PLATE_L, PLATE_W, PLATE_H,
        align=(Align.CENTER, Align.CENTER, Align.MIN))

    # Clamp ring: hollow cylinder, axis parallel to Y through (x=0, z=18),
    # y in [-8,8], outer r=15, inner r=10.
    # Lowest point of ring: z = 18 - 15 = 3 -> overlaps plate by 1 mm.
    with Locations((RING_CENTER_X, 0, RING_CENTER_Z)):
        Cylinder(RING_R_OUT, RING_LEN,
                 rotation=(90, 0, 0),
                 align=(Align.CENTER, Align.CENTER, Align.CENTER),
                 mode=Mode.ADD)

    # Bore through the ring along Y
    with Locations((RING_CENTER_X, 0, RING_CENTER_Z)):
        Cylinder(RING_R_IN, RING_LEN * 2,
                 rotation=(90, 0, 0),
                 align=(Align.CENTER, Align.CENTER, Align.CENTER),
                 mode=Mode.SUBTRACT)

    # Two mounting through-holes along Z through the plate
    with Locations((HOLE_X, HOLE_Y, 0), (-HOLE_X, HOLE_Y, 0)):
        Cylinder(HOLE_D / 2, PLATE_H * 2,
                 align=(Align.CENTER, Align.CENTER, Align.CENTER),
                 mode=Mode.SUBTRACT)

export_stl(p.part, "out.stl")
