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

# Base plate: x in [-20,20], y in [-15,15], z in [0,4]
plate = cq.Workplane("XY").box(PLATE_L, PLATE_W, PLATE_T, centered=(True, True, False))

# Clamp ring: hollow cylinder, axis parallel to Y through (x=0, z=18), y in [-8,8]
# Build on XZ plane (normal +Y), centered at y=0
ring_outer = (
    cq.Workplane("XZ")
    .center(RING_CX, RING_CZ)
    .circle(RING_R_OUT)
    .extrude(RING_LEN / 2.0, both=True)
)
ring_inner = (
    cq.Workplane("XZ")
    .center(RING_CX, RING_CZ)
    .circle(RING_R_IN)
    .extrude(RING_LEN / 2.0 + 1.0, both=True)
)
ring = ring_outer.cut(ring_inner)

# Fuse plate and ring (ring penetrates plate by 1 mm: lowest point z=3)
result = plate.union(ring)

# Two through-holes along Z at (x=15, y=0) and (x=-15, y=0)
result = (
    result.faces(">Z")
    .workplane(centerOption="CenterOfBoundBox")
    .pushPoints([(HOLE_X, 0.0), (-HOLE_X, 0.0)])
    .hole(HOLE_D)
)

cq.exporters.export(result, "out.stl")
