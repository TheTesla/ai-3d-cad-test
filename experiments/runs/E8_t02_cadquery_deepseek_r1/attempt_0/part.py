import cadquery as cq

# Parameter (mm)
plate_length_x = 40.0
plate_width_y = 30.0
plate_height_z = 4.0

ring_center_z = 18.0
ring_outer_radius = 15.0
ring_inner_radius = 10.0
ring_length_y = 16.0

mount_hole_diameter = 4.5
mount_hole_radius = mount_hole_diameter / 2.0
mount_hole_x = 15.0
mount_hole_y = 0.0

# Grundplatte: x in [-20,20], y in [-15,15], z in [0,4]
plate = cq.Solid.makeBox(
    plate_length_x,
    plate_width_y,
    plate_height_z,
    pnt=cq.Vector(-plate_length_x / 2.0, -plate_width_y / 2.0, 0.0),
)

# Klemmring: Achse parallel Y durch (x=0, z=18), y in [-8,8]
ring_outer = cq.Solid.makeCylinder(
    ring_outer_radius,
    ring_length_y,
    pnt=cq.Vector(0.0, -ring_length_y / 2.0, ring_center_z),
    dir=cq.Vector(0.0, 1.0, 0.0),
)

# Innenbohrung des Rings, etwas länger zum sicheren Durchschneiden
ring_inner_cutter = cq.Solid.makeCylinder(
    ring_inner_radius,
    ring_length_y + 4.0,
    pnt=cq.Vector(0.0, -(ring_length_y + 4.0) / 2.0, ring_center_z),
    dir=cq.Vector(0.0, 1.0, 0.0),
)

# Platte und Ring zu einem Körper vereinigen, Ringbohrung ausschneiden
body = plate.fuse(ring_outer).cut(ring_inner_cutter)

# Zwei Montagebohrungen entlang Z durch die gesamte Platte
for x in (-mount_hole_x, mount_hole_x):
    hole_cutter = cq.Solid.makeCylinder(
        mount_hole_radius,
        plate_height_z + 2.0,
        pnt=cq.Vector(x, mount_hole_y, -1.0),
        dir=cq.Vector(0.0, 0.0, 1.0),
    )
    body = body.cut(hole_cutter)

cq.exporters.export(body, "out.stl")
