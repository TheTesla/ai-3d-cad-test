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
hole_d = 4.5
hole_x = 15.0

# 1) Base plate: 40 x 30 x 4, x in [-20,20], y in [-15,15], z in [0,4]
plate = cq.Workplane("XY").box(plate_L, plate_W, plate_T, centered=(True, True, False))

# 2) Clamp ring: hollow cylinder, axis parallel to Y through (x=0, z=18),
#    R_out=15, R_in=10, length 16 along Y centered at y=0.
#    Lowest point z = ring_cz - ring_R_out = 3 -> overlaps plate by 1 mm.
ring_outer = (
    cq.Workplane("XZ")
    .center(ring_cz, ring_cx)
    .circle(ring_R_out)
    .extrude(-ring_L / 2.0, both=True)
)
ring_inner = (
    cq.Workplane("XZ")
    .center(ring_cz, ring_cx)
    .circle(ring_R_in)
    .extrude(-(ring_L / 2.0 + 1.0), both=True)
)
ring = ring_outer.cut(ring_inner)

# Union plate + ring
body = plate.union(ring)

# 3) Mounting holes: through-holes along Z, d=4.5 at (±15, 0), extended beyond plate
holes = (
    cq.Workplane("XY")
    .pushPoints([(hole_x, 0.0), (-hole_x, 0.0)])
    .circle(hole_d / 2.0)
    .extrude(plate_T + 2.0)
    .translate((0, 0, -1.0))
)
body = body.cut(holes)

# Clean and validate
body = body.clean()
solid = body.val()
assert solid.isValid(), "Resulting solid is not valid"
solids = body.solids().vals()
assert len(solids) == 1, f"Expected single solid, got {len(solids)}"
bb = solid.BoundingBox()
assert abs(bb.xlen - plate_L) < 1e-3, "Bounding box X mismatch"
assert abs(bb.ylen - plate_W) < 1e-3, "Bounding box Y mismatch"
assert abs(bb.zlen - (ring_cz + ring_R_out)) < 1e-3, "Bounding box Z mismatch"

# Export
cq.exporters.export(body, "out.stl", tolerance=0.001, angularTolerance=0.1)
