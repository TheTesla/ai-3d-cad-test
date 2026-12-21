import FreeCAD as App
import Part

# Parameter (mm)
plate_length_x = 40.0
plate_width_y = 30.0
plate_height_z = 4.0
plate_x_min = -plate_length_x / 2.0   # -20
plate_y_min = -plate_width_y / 2.0    # -15

ring_center_x = 0.0
ring_center_z = 18.0
ring_outer_radius = 15.0
ring_inner_radius = 10.0
ring_length_y = 16.0
ring_y_min = -ring_length_y / 2.0     # -8

mount_hole_diameter = 4.5
mount_hole_radius = mount_hole_diameter / 2.0
mount_hole_x = 15.0
mount_hole_y = 0.0
cut_margin = 1.0

# Grundplatte: 40 x 30 x 4, x in [-20,20], y in [-15,15], z in [0,4]
plate = Part.makeBox(
    plate_length_x,
    plate_width_y,
    plate_height_z,
    App.Vector(plate_x_min, plate_y_min, 0.0)
)

# Klemmring-Außenkörper: Achse parallel Y durch (x=0, z=18)
# Außenradius 15, Länge 16 entlang Y, y in [-8,8]
ring_outer = Part.makeCylinder(
    ring_outer_radius,
    ring_length_y,
    App.Vector(ring_center_x, ring_y_min, ring_center_z),
    App.Vector(0.0, 1.0, 0.0)
)

# Vereinigen von Platte und Ring
shape = plate.fuse(ring_outer)
shape = shape.removeSplitter()

# Ringbohrung: Innenradius 10, durchgehend entlang Y
ring_inner_cut = Part.makeCylinder(
    ring_inner_radius,
    ring_length_y + 2.0 * cut_margin,
    App.Vector(ring_center_x, ring_y_min - cut_margin, ring_center_z),
    App.Vector(0.0, 1.0, 0.0)
)
shape = shape.cut(ring_inner_cut)

# Montagebohrungen: Durchmesser 4.5, entlang Z durch die gesamte Platte
hole_right = Part.makeCylinder(
    mount_hole_radius,
    plate_height_z + 2.0 * cut_margin,
    App.Vector(mount_hole_x, mount_hole_y, -cut_margin),
    App.Vector(0.0, 0.0, 1.0)
)
hole_left = Part.makeCylinder(
    mount_hole_radius,
    plate_height_z + 2.0 * cut_margin,
    App.Vector(-mount_hole_x, mount_hole_y, -cut_margin),
    App.Vector(0.0, 0.0, 1.0)
)
shape = shape.cut(hole_right)
shape = shape.cut(hole_left)
shape = shape.removeSplitter()

print("valid:", shape.isValid())
print("solids:", len(shape.Solids))
print("volume:", shape.Volume)
print("bbox:", shape.BoundBox)

shape.exportStl("out.stl")
