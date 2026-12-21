import cadquery as cq

# --- Parameter (mm) ---
PLATE_X = 40.0
PLATE_Y = 30.0
PLATE_Z = 4.0

RING_RO = 15.0
RING_RI = 10.0
RING_LEN = 16.0
RING_AXIS_Z = 18.0

HOLE_D = 4.5
HOLE_X = 15.0
HOLE_Y = 0.0

# --- Grundplatte: x [-20,20], y [-15,15], z [0,4] ---
plate = cq.Solid.makeBox(
    PLATE_X,
    PLATE_Y,
    PLATE_Z,
    cq.Vector(-PLATE_X / 2.0, -PLATE_Y / 2.0, 0.0),
)

# --- Aussenring: Achse parallel Y durch (x=0, z=18), y in [-8,8] ---
ring_outer = cq.Solid.makeCylinder(
    RING_RO,
    RING_LEN,
    cq.Vector(0.0, -RING_LEN / 2.0, RING_AXIS_Z),
    cq.Vector(0.0, 1.0, 0.0),
)

# --- Union Platte + Aussenring ---
body = plate.fuse(ring_outer)

# --- Ringbohrung: R10, laenger als Ring fuer sauberen Durchgang ---
BORE_LEN = RING_LEN + 4.0
ring_inner = cq.Solid.makeCylinder(
    RING_RI,
    BORE_LEN,
    cq.Vector(0.0, -BORE_LEN / 2.0, RING_AXIS_Z),
    cq.Vector(0.0, 1.0, 0.0),
)
body = body.cut(ring_inner)

# --- Montagebohrungen Ø4.5 entlang Z bei (+/-15, 0), durch Platte ---
HOLE_R = HOLE_D / 2.0
HOLE_HEIGHT = PLATE_Z + 2.0
HOLE_Z_START = -1.0
for hx in (-HOLE_X, HOLE_X):
    hole = cq.Solid.makeCylinder(
        HOLE_R,
        HOLE_HEIGHT,
        cq.Vector(hx, HOLE_Y, HOLE_Z_START),
        cq.Vector(0.0, 0.0, 1.0),
    )
    body = body.cut(hole)

# --- Bereinigen und exportieren ---
body = body.clean()
cq.exporters.export(body, "out.stl")
