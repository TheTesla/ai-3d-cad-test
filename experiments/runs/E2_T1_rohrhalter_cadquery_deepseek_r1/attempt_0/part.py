import cadquery as cq

# --- Parameter (mm) ---
PLATE_L = 40.0          # X
PLATE_W = 30.0          # Y
PLATE_H = 4.0           # Z
PLATE_MIN_X = -20.0
PLATE_MIN_Y = -15.0
PLATE_MIN_Z = 0.0

RING_AXIS_X = 0.0
RING_AXIS_Z = 18.0
RING_OUTER_R = 15.0
RING_INNER_R = 10.0
RING_LENGTH = 16.0      # along Y, centered at y=0

MOUNT_HOLE_D = 4.5
MOUNT_HOLE_R = MOUNT_HOLE_D / 2.0
MOUNT_X = 15.0
MOUNT_Y = 0.0

OVERCUT = 1.0           # ensures clean through-cuts

# --- Grundplatte: 40 x 30 x 4, x[-20,20], y[-15,15], z[0,4] ---
plate = cq.Solid.makeBox(
    PLATE_L,
    PLATE_W,
    PLATE_H,
    pnt=cq.Vector(PLATE_MIN_X, PLATE_MIN_Y, PLATE_MIN_Z),
)

# --- Außenkörper des Klemmrings: Achse parallel Y durch (x=0, z=18) ---
ring_outer = cq.Solid.makeCylinder(
    RING_OUTER_R,
    RING_LENGTH,
    pnt=cq.Vector(
        RING_AXIS_X,
        -RING_LENGTH / 2.0,
        RING_AXIS_Z,
    ),
    dir=cq.Vector(0, 1, 0),
)

# --- Verbinden zu einem Körper ---
body = plate.fuse(ring_outer)

# --- Ringbohrung r=10, durchgängig entlang Y ---
ring_bore = cq.Solid.makeCylinder(
    RING_INNER_R,
    RING_LENGTH + 2.0 * OVERCUT,
    pnt=cq.Vector(
        RING_AXIS_X,
        -RING_LENGTH / 2.0 - OVERCUT,
        RING_AXIS_Z,
    ),
    dir=cq.Vector(0, 1, 0),
)
body = body.cut(ring_bore)

# --- Zwei Montagebohrungen d=4.5 entlang Z durch die Platte ---
for sign in (-1.0, 1.0):
    mount_hole = cq.Solid.makeCylinder(
        MOUNT_HOLE_R,
        PLATE_H + 2.0 * OVERCUT,
        pnt=cq.Vector(
            sign * MOUNT_X,
            MOUNT_Y,
            PLATE_MIN_Z - OVERCUT,
        ),
        dir=cq.Vector(0, 0, 1),
    )
    body = body.cut(mount_hole)

# --- Export ---
result = cq.Workplane("XY").newObject([body])
cq.exporters.export(result, "out.stl")
