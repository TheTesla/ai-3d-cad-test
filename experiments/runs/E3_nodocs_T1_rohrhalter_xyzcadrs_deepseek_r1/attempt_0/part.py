from xyzcadrs import *

# Parametrische Maße (mm)
plate_x = 40.0
plate_y = 30.0
plate_z = 4.0

ring_outer_r = 15.0
ring_inner_r = 10.0
ring_len_y = 16.0
ring_center_z = 18.0

hole_d = 4.5
hole_r = hole_d / 2.0
hole_x = 15.0

resolution = 0.1


@sketch
def part(x, y, z):
    return (
        (
            (x >= -plate_x / 2.0) and
            (x <= plate_x / 2.0) and
            (y >= -plate_y / 2.0) and
            (y <= plate_y / 2.0) and
            (z >= 0.0) and
            (z <= plate_z) and
            not (
                (((x - hole_x) * (x - hole_x) + y * y) <= hole_r * hole_r) or
                (((x + hole_x) * (x + hole_x) + y * y) <= hole_r * hole_r)
            )
        )
        or
        (
            (y >= -ring_len_y / 2.0) and
            (y <= ring_len_y / 2.0) and
            ((x * x + (z - ring_center_z) * (z - ring_center_z)) <= ring_outer_r * ring_outer_r) and
            not ((x * x + (z - ring_center_z) * (z - ring_center_z)) <= ring_inner_r * ring_inner_r)
        )
    )


render(part, "out.stl", resolution)
