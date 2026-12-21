from build123d import *

# Parameters (mm)
plate_x = 40.0
plate_y = 30.0
plate_z = 4.0

ring_outer_radius = 15.0
ring_inner_radius = 10.0
ring_length = 16.0
ring_center_z = 18.0

hole_diameter = 4.5
hole_radius = hole_diameter / 2.0
hole_x_offset = 15.0
hole_extra_length = 4.0

# Base plate: x in [-20, 20], y in [-15, 15], z in [0, 4]
plate = Box(
    plate_x,
    plate_y,
    plate_z,
    align=(Align.CENTER, Align.CENTER, Align.MIN),
)

# Clamping ring outer cylinder: axis parallel to Y through (x=0, z=18)
ring_outer = Pos(0, 0, ring_center_z) * Cylinder(
    ring_outer_radius,
    ring_length,
    rotation=(90, 0, 0),
)

# Inner bore of the clamping ring (slightly longer for a clean through-cut)
ring_inner = Pos(0, 0, ring_center_z) * Cylinder(
    ring_inner_radius,
    ring_length + 2.0 * hole_extra_length,
    rotation=(90, 0, 0),
)

# Combine plate and ring, then remove the ring bore
part = plate + ring_outer - ring_inner

# Two mounting holes through the plate along Z
hole_length = plate_z + 2.0 * hole_extra_length
for x_sign in (-1.0, 1.0):
    hole = Pos(x_sign * hole_x_offset, 0, plate_z / 2.0) * Cylinder(
        hole_radius,
        hole_length,
    )
    part = part - hole

# Export STL
export_stl(part, "out.stl")
