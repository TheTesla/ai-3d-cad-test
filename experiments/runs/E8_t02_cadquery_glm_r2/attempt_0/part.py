import cadquery as cq

# Parameters (mm)
PLATE_L = 40.0      # X extent
PLATE_W = 30.0      # Y extent
PLATE_H = 4.0       # Z extent
RING_R_OUT = 15.0
RING_R_IN = 10.0
RING_LEN = 16.0     # along Y
RING_CX = 0.0
RING_CZ = 18.0      # ring axis center height
RING_PENETRATION = 1.0  # ring dips 1 mm into plate (lowest point z=3)
HOLE_D = 4.5
HOLE_X = 15.0

# Base plate: x in [-20,20], y in [-15,15], z in [0,4]
plate = cq.Workplane("XY").box(PLATE_L, PLATE_W, PLATE_H, centered=(True, True, False))

# Klemmring: hollow cylinder, axis parallel to Y through (x=0, z=18)
# Outer cylinder: y in [-8,8], lowest point z = 18 - 15 = 3 (1 mm into plate)
ring_outer = (
    cq.Workplane("XZ")
    .center(RING_CZ, RING_CX)  # on XZ plane: local x -> global Z, local y -> global X
    .circle(RING_R_OUT)
    .extrude(RING_LEN / 2.0, both=True)
)
ring_inner = (
    cq.Workplane("XZ")
    .center(RING_CZ, RING_CX)
    .circle(RING_R_IN)
    .extrude(RING_LEN / 2.0 + 1.0, both=True)
)
ring = ring_outer.cut(ring_inner)

# Fuse ring with plate (single connected solid)
result = plate.union(ring)

# Two through-holes along Z at (x=15, y=0) and (x=-15, y=0)
result = (
    result.faces(">Z")
    .workplane()
    .pushPoints([(HOLE_X, 0.0), (-HOLE_X, 0.0)])
    .hole(HOLE_D)
)

# Export
cq.exporters.export(result, "out.stl")
