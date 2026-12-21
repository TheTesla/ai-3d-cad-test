from xyzcadrs import *

# Parameters (mm)
PLATE_X = 40.0
PLATE_Y = 30.0
PLATE_Z = 4.0
PLATE_X_MIN = -20.0
PLATE_X_MAX = 20.0
PLATE_Y_MIN = -15.0
PLATE_Y_MAX = 15.0

RING_OUTER_R = 15.0
RING_INNER_R = 10.0
RING_AXIS_X = 0.0
RING_AXIS_Z = 18.0
RING_LENGTH = 16.0
RING_Y_MIN = -8.0
RING_Y_MAX = 8.0
RING_PENETRATION = 1.0  # ring bottom at z=3, overlapping plate by 1mm

HOLE_DIA = 4.5
HOLE_R = HOLE_DIA / 2.0
HOLE_X1 = 15.0
HOLE_X2 = -15.0
HOLE_Y = 0.0

def make_body():
    # Base plate: box x in [-20,20], y in [-15,15], z in [0,4]
    plate = box(PLATE_X_MIN, PLATE_X_MAX, PLATE_Y_MIN, PLATE_Y_MAX, 0.0, PLATE_Z)

    # Klemmring: hollow cylinder, axis parallel to Y through (x=0, z=18)
    # Outer radius 15, inner radius 10, length 16 along Y centered at y=0
    # Ring bottom point: z = 18 - 15 = 3 (penetrates plate by 1 mm)
    ring_outer = cylinder_y(RING_AXIS_X, RING_AXIS_Z, RING_OUTER_R, RING_Y_MIN, RING_Y_MAX)
    ring_inner = cylinder_y(RING_AXIS_X, RING_AXIS_Z, RING_INNER_R, RING_Y_MIN - 1.0, RING_Y_MAX + 1.0)
    ring = ring_outer - ring_inner

    # Union of plate and ring
    body = plate + ring

    # Two through-holes along Z, diameter 4.5 at (x=15, y=0) and (x=-15, y=0)
    hole1 = cylinder_z(HOLE_X1, HOLE_Y, HOLE_R, -1.0, PLATE_Z + 1.0)
    hole2 = cylinder_z(HOLE_X2, HOLE_Y, HOLE_R, -1.0, PLATE_Z + 1.0)
    body = body - hole1 - hole2

    return body

body = make_body()
export_stl(body, "out.stl")
