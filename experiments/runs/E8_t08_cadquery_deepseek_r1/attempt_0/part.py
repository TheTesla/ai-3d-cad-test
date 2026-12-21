import cadquery as cq

# ------------------------------------------------------------
# Parametric dimensions (mm)
# ------------------------------------------------------------
PLATE_X = 40.0
PLATE_Y = 30.0
PLATE_Z = 4.0

RING_OUTER_R = 15.0
RING_INNER_R = 10.0
RING_LENGTH = 16.0
RING_CENTER_Z = 18.0
RING_Y_START = -8.0
RING_CUT_Y_START = -9.0
RING_CUT_LENGTH = 18.0

HOLE_D = 4.5
HOLE_R = HOLE_D / 2.0
HOLE_X = 15.0
HOLE_CUT_Z_START = -1.0
HOLE_CUT_HEIGHT = 6.0

# ------------------------------------------------------------
# Base plate: x in [-20, 20], y in [-15, 15], z in [0, 4]
# ------------------------------------------------------------
plate = cq.Solid.makeBox(
    PLATE_X,
    PLATE_Y,
    PLATE_Z,
    pnt=cq.Vector(-PLATE_X / 2.0, -PLATE_Y / 2.0, 0.0),
)

# ------------------------------------------------------------
# Clamping ring: axis parallel to Y through (x=0, z=18)
# Outer radius 15, inner radius 10, y in [-8, 8]
# ------------------------------------------------------------
ring_outer = cq.Solid.makeCylinder(
    RING_OUTER_R,
    RING_LENGTH,
    pnt=cq.Vector(0.0, RING_Y_START, RING_CENTER_Z),
    dir=cq.Vector(0.0, 1.0, 0.0),
)

ring_inner_cut = cq.Solid.makeCylinder(
    RING_INNER_R,
    RING_CUT_LENGTH,
    pnt=cq.Vector(0.0, RING_CUT_Y_START, RING_CENTER_Z),
    dir=cq.Vector(0.0, 1.0, 0.0),
)

# ------------------------------------------------------------
# Mounting holes: diameter 4.5 through the plate at x = +/-15, y = 0
# Cut cylinders are limited to the plate region so the ring is not affected.
# ------------------------------------------------------------
hole_pos = cq.Solid.makeCylinder(
    HOLE_R,
    HOLE_CUT_HEIGHT,
    pnt=cq.Vector(HOLE_X, 0.0, HOLE_CUT_Z_START),
    dir=cq.Vector(0.0, 0.0, 1.0),
)

hole_neg = cq.Solid.makeCylinder(
    HOLE_R,
    HOLE_CUT_HEIGHT,
    pnt=cq.Vector(-HOLE_X, 0.0, HOLE_CUT_Z_START),
    dir=cq.Vector(0.0, 0.0, 1.0),
)

# ------------------------------------------------------------
# Combine into one connected solid
# ------------------------------------------------------------
body = plate.fuse(ring_outer)
body = body.cut(ring_inner_cut)
body = body.cut(hole_pos)
body = body.cut(hole_neg)

result = cq.Workplane("XY").newObject([body])

# ------------------------------------------------------------
# Export
# ------------------------------------------------------------
cq.exporters.export(result, "out.stl")
