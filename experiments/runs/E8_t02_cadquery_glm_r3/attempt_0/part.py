import cadquery as cq

# Parameters (mm)
PLATE_L = 40.0      # X extent
PLATE_W = 30.0      # Y extent
PLATE_H = 4.0       # Z extent
RING_R_OUT = 15.0   # outer radius
RING_R_IN = 10.0    # inner radius (bore)
RING_LEN = 16.0     # length along Y
RING_CX = 0.0       # ring axis x
RING_CZ = 18.0      # ring axis z
RING_OVERLAP = 1.0  # ring dips 1 mm into plate (lowest point z=3)
HOLE_D = 4.5        # mounting hole diameter
HOLE_X = 15.0       # hole x positions (+/-)
HOLE_Y = 0.0        # hole y position

# Base plate: x in [-20,20], y in [-15,15], z in [0,4]
plate = (
    cq.Workplane("XY")
    .box(PLATE_L, PLATE_W, PLATE_H, centered=(True, True, False))
)

# Clamp ring: hollow cylinder, axis parallel to Y through (x=0, z=18),
# y in [-8,8]. Built as solid cylinder minus bore, then fused with plate.
ring_outer = cq.Solid.makeCylinder(
    RING_R_OUT,
    RING_LEN,
    pnt=cq.Vector(RING_CX, -RING_LEN / 2.0, RING_CZ),
    dir=cq.Vector(0, 1, 0),
)
ring_bore = cq.Solid.makeCylinder(
    RING_R_IN,
    RING_LEN + 2.0,
    pnt=cq.Vector(RING_CX, -RING_LEN / 2.0 - 1.0, RING_CZ),
    dir=cq.Vector(0, 1, 0),
)
ring = cq.Workplane("XY").newObject([ring_outer.cut(ring_bore)])

# Fuse ring with plate (ring lowest point z = 18 - 15 = 3, overlapping plate by 1 mm)
result = plate.union(ring)

# Two through-holes along Z at (x=15, y=0) and (x=-15, y=0)
result = (
    result.faces(">Z")
    .workplane()
    .pushPoints([(HOLE_X, HOLE_Y), (-HOLE_X, HOLE_Y)])
    .hole(HOLE_D)
)

# Export
cq.exporters.export(result, "out.stl")
