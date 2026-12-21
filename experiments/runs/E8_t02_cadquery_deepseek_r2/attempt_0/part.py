import cadquery as cq

# Parameter (mm)
plate_x = 40.0
plate_y = 30.0
plate_z = 4.0
plate_x_min = -20.0
plate_y_min = -15.0

ring_axis_x = 0.0
ring_axis_z = 18.0
ring_outer_r = 15.0
ring_inner_r = 10.0
ring_length = 16.0
ring_y_start = -8.0

mount_hole_d = 4.5
mount_hole_r = mount_hole_d / 2.0
mount_hole_x = 15.0
mount_hole_y = 0.0
mount_hole_z_start = -1.0
mount_hole_len = plate_z + 2.0

# Grundplatte: x [-20,20], y [-15,15], z [0,4]
plate = cq.Solid.makeBox(
    plate_x,
    plate_y,
    plate_z,
    pnt=cq.Vector(plate_x_min, plate_y_min, 0.0),
)

# Klemmring außen: Achse parallel Y durch (x=0, z=18), r=15, y in [-8,8]
ring_outer = cq.Solid.makeCylinder(
    ring_outer_r,
    ring_length,
    pnt=cq.Vector(ring_axis_x, ring_y_start, ring_axis_z),
    dir=cq.Vector(0.0, 1.0, 0.0),
)

# Ring mit Platte verbinden
body = plate.fuse(ring_outer)

# Ringbohrung frei schneiden: r=10, Achse parallel Y durch (x=0, z=18)
bore_margin = 2.0
ring_bore = cq.Solid.makeCylinder(
    ring_inner_r,
    ring_length + 2.0 * bore_margin,
    pnt=cq.Vector(ring_axis_x, ring_y_start - bore_margin, ring_axis_z),
    dir=cq.Vector(0.0, 1.0, 0.0),
)
body = body.cut(ring_bore)

# Zwei Montagebohrungen durch die gesamte Platte, d=4.5, entlang Z
for hx in (-mount_hole_x, mount_hole_x):
    hole = cq.Solid.makeCylinder(
        mount_hole_r,
        mount_hole_len,
        pnt=cq.Vector(hx, mount_hole_y, mount_hole_z_start),
        dir=cq.Vector(0.0, 0.0, 1.0),
    )
    body = body.cut(hole)

# STL exportieren
cq.exporters.export(body, "out.stl", tolerance=0.05, angularTolerance=0.1)
