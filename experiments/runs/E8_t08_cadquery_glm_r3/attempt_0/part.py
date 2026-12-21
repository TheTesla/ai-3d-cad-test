import cadquery as cq

# Parameters (mm)
PLATE_L = 40.0      # X
PLATE_W = 30.0      # Y
PLATE_T = 4.0       # Z
RING_R_OUT = 15.0
RING_R_IN = 10.0
RING_LEN = 16.0     # along Y
RING_CX = 0.0
RING_CZ = 18.0
HOLE_D = 4.5
HOLE_X = 15.0

# Base plate: 40 x 30 x 4, sitting on z=0
plate = cq.Workplane("XY").box(PLATE_L, PLATE_W, PLATE_T,
                               centered=(True, True, False))

# Klemmring: hollow cylinder, axis parallel to Y, center at (x=0, z=18), y in [-8, 8]
# Outer cylinder along Y
ring_outer = cq.Solid.makeCylinder(
    RING_R_OUT,
    RING_LEN,
    pnt=cq.Vector(RING_CX, -RING_LEN / 2.0, RING_CZ),
    dir=cq.Vector(0, 1, 0),
)
ring_inner = cq.Solid.makeCylinder(
    RING_R_IN,
    RING_LEN + 2.0,
    pnt=cq.Vector(RING_CX, -RING_LEN / 2.0 - 1.0, RING_CZ),
    dir=cq.Vector(0, 1, 0),
)
ring = cq.Workplane(obj=ring_outer).cut(cq.Workplane(obj=ring_inner))

# Fuse ring with plate (ring penetrates plate by 1 mm: lowest point z = 3)
part = plate.union(ring)

# Two mounting through-holes along Z at (x=+/-15, y=0)
part = (
    part.faces(">Z")
    .workplane()
    .pushPoints([(HOLE_X, 0.0), (-HOLE_X, 0.0)])
    .hole(HOLE_D)
)

# Single solid result
result = part.val()

cq.exporters.export(result, "out.stl")
