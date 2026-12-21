import cadquery as cq

# Parametric dimensions (mm)
plate_x = 40.0
plate_y = 30.0
plate_z = 4.0

ring_axis_z = 18.0
ring_outer_r = 15.0
ring_inner_r = 10.0
ring_length = 16.0

mount_hole_d = 4.5
mount_hole_r = mount_hole_d / 2.0
mount_hole_x = 15.0
mount_hole_y = 0.0

cut_margin = 1.0

# Base plate: x in [-20, 20], y in [-15, 15], z in [0, 4]
plate = cq.Solid.makeBox(
    plate_x,
    plate_y,
    plate_z,
    pnt=cq.Vector(-plate_x / 2.0, -plate_y / 2.0, 0.0),
)

# Clamping ring outer cylinder, axis parallel to Y through (x=0, z=18)
ring_y_min = -ring_length / 2.0
ring_outer = cq.Solid.makeCylinder(
    ring_outer_r,
    ring_length,
    pnt=cq.Vector(0.0, ring_y_min, ring_axis_z),
    dir=cq.Vector(0.0, 1.0, 0.0),
)

# Inner bore of the ring (slightly extended along Y for clean cutting)
ring_inner = cq.Solid.makeCylinder(
    ring_inner_r,
    ring_length + 2.0 * cut_margin,
    pnt=cq.Vector(0.0, ring_y_min - cut_margin, ring_axis_z),
    dir=cq.Vector(0.0, 1.0, 0.0),
)

# Fuse plate and ring, then cut the free ring bore
body = plate.fuse(ring_outer)
body = body.cut(ring_inner)

# Two through-holes along Z at x = +/-15, y = 0
for hx in (-mount_hole_x, mount_hole_x):
    hole = cq.Solid.makeCylinder(
        mount_hole_r,
        plate_z + 2.0 * cut_margin,
        pnt=cq.Vector(hx, mount_hole_y, -cut_margin),
        dir=cq.Vector(0.0, 0.0, 1.0),
    )
    body = body.cut(hole)

# Export single connected solid
cq.exporters.export(body, "out.stl")
