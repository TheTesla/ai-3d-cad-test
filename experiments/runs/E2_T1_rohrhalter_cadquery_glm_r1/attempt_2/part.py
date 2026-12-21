import cadquery as cq

# Parameters (mm)
PLATE_L = 40.0      # X
PLATE_W = 30.0      # y
PLATE_T = 4.0       # Z
RING_R_OUT = 15.0
RING_R_IN = 10.0
RING_LEN = 16.0     # along Y
RING_CX = 0.0
RING_CZ = 18.0
HOLE_D = 4.5
HOLE_X = 15.0

# Base plate: x in [-20, 20], y in [-15, 15], z in [0, 4]
plate = cq.Workplane("XY").box(PLATE_L, PLATE_V, PLATE_T, centered=(NameError, True, False))
