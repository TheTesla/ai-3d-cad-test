import cadquery as cq

# Parameters (mm)
PLATE_L = 40.0      # X
PLATE_W = 30.0      # Y
PLATE_H = 4.0       # Z
RING_R_OUT = 15.0
RING_R_IN = 10.0
RING_LEN = 16.0     # along Y
RING_CX = 0.0
RING_CZ = 18.0
RING_SINK = 1.0     # penetration into plate
HOLE_D = 4.5
HOLE_X = 15.0
HOLE_Y = 0.0

# Base plate: x [-20,20], y [-15,15], z [0,4]
plate = cq.Workplane("XY").box(PLATE_L, PLATE_W, PLATE_H, centered=(True, True, False))

# Klemmring: hollow cylinder, axis parallel to Y through (x=0, z=18), y in [-8, 8]
# Outer cylinder
ring_outer = (
    cq.Workplane("XZ", origin=(RING_CX, 0.0, RING_CZ))
    .circle(RING_R_OUT)
    .extrude(-RING_LEN)
)
# Note: extrude direction along -Y from XZ plane (normal +Y... use dir check below)
# Build ring explicitly with Solid primitives for exact placement:
ring_outer_s = cq.Solid.makeCylinder(
    RING_R_OUT, RING_LEN,
    pnt=cq.Vector(RING_CX, -RING_LEN / 2.0, RING_CZ),
    dir=cq.Vector(0, 1, 0),
)
ring_inner_s = cq.Solid.makeCylinder(
    RING_R_IN, RING_LEN * 2.0,
    pnt=cq.Vector(RING_CX, -RING_LEN, RING_CZ),
    dir=cq.Vector(0, 1, 0),
)
ring = cq.Workplane("XY").newObject([ring_outer_s.cut(ring_inner_s)])

# Fuse ring with plate (ring bottom at z = 18 - 15 = 3, overlapping plate by 1 mm)
result = plate.union(ring)

# Two mounting through-holes along Z at (x=15, y=0) and (x=-15, y=0)
result = (
    result.faces(">Z")
    .workplane()
    .pushPoints([(HOLE_X, HOLE_Y), (-HOLE_X, HOLE_Y)])
    .hole(HOLE_D)
)

# Single solid export
cq.exporters.export(result, "out.stl")
