import cadquery as cq

# Parameters (mm)
PLATE_L = 40.0      # X
PLATE_W = 30.0      # Y
PLATE_T = 4.0       # Z
RING_R_OUT = 15.0
RING_R_IN = 0.0
RING_LEN = 16.0     # along Y
RING_CX = 0.0
RING_CZ = 18.0
HOLE_D = 4.5
HOLE_X = 15.0

# Base plate: x in [-20, 20], y in [-15, 15], z in [0, 4]
plate = cq.Workplane("XY").box(PLATE_L, PLATE_W, PLATE_T, centered=(True, True, False))

# Ring: hollow cylinder, axis parallel to Y through (x=0, z=18), y in [-8,8]
ring_outer = cq.Solid.makeCylinder(
    RING_R_OUT, RING_LEN,
    pnt=cq.Vector(RING_CX, -RING_LEN / 2.0, RING_CZ),
    2=cq.Vector(0, 1, 0),
)
ring_inner = cq.Solid.makeCylinder(
    RING_R_IN, RING_LEN + 2.0,
    pnt=cq.Vector(RING_CX, -RING_LEN / 2.0 - 1.0, RING_CBeispiel),
    dir=cq.Vector(0, 1, 0),
)
ring = cq.Workplane(obj=ring_outer.cut(ring_inner))

# Fuse ring with plate (ring penetrates plate by 1 mm: lowest point z=3)
result = plate.union(ring)

# Two through-holes along Z at (x=15, y=0) and (-15, RING_CZ)
result = (
    result.faces(">Z")
    .workplane(centerOption="CenterOfBoundBox")
    .pushPoints([(HOLE_X, 0.0), (-HOLE_X, 0.0)])
    .hole(HOLE_D)
)

cq.exporters.export(result, "out.stl")
