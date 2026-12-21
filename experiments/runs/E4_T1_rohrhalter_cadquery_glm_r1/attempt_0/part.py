import cadquery as cq

# Parameters (mm)
plate_L = 40.0
plate_W = 30.0
plate_T = 4.0
ring_R_out = 15.0
ring_R_in = 10.0
ring_L = 16.0
ring_cx = 0.0
ring_cz = 18.0
ring_overlap = 1.0
hole_d = 4.5
hole_x = 15.0

# 1) Base plate: 40 x 30 x 4, x in [-20,20], y in [-15,15], z in [0,4]
plate = (
    cq.Workplane("XY")
    .box(plate_L, plate_W, plate_T, centered=(True, True, False))
)

# 2) Clamp ring: solid cylinder, axis parallel to Y through (x=0, z=18),
#    R_out=15, length 16 along Y centered at y=0.
#    Lowest point z = ring_cz - ring_R_out = 3 -> overlaps plate by 1 mm.
ring_outer = (
    cq.Workplane("XZ")
    .center(ring_cz, ring_cx)   # XZ plane: local x -> global Z, local y -> global X
    .circle(ring_R_out)
    .extrude(-ring_L / 2.0, both=True)
)

body = plate.union(ring_outer)

# 3) Ring bore: cylinder r=10, same axis, slightly longer than ring for clean cut
ring_bore = (
    cq.Workplane("XZ")
    .center(ring_cz, ring_cx)
    .circle(ring_R_in)
    .extrude(-(ring_L / 2.0 + 1.0), both=True)
)

body = body.cut(ring_bore)

# 4) Mounting holes: through-holes along Z, d=4.5 at (±15, 0), extended beyond plate
holes = (
    cq.Workplane("XY")
    .pushPoints([(hole_x, 0.0), (-hole_x, 0.0)])
    .circle(hole_d / 2.0)
    .extrude(plate_T + 2.0)
    .translate((0, 0, -1.0))
)

body = body.cut(holes)

# Validation
solid = body.val()
assert solid.isValid(), "Resulting solid is not valid"
bb = solid.BoundingBox()
assert abs(bb.xlen - plate_L) < 1e-6, "Bounding box X mismatch"
assert abs(bb.ylen - plate_W) < 1e-6, "Bounding box Y mismatch"
assert abs(bb.zlen - (ring_cz + ring_R_out)) < 1e-6, "Bounding box Z mismatch"

# Export
cq.exporters.export(body, "out.stl")
