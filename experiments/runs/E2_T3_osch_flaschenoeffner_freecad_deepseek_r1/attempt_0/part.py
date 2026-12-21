import FreeCAD as App
import Part

# ---------------------------------------------------------------------------
# Parameters (mm)
# ---------------------------------------------------------------------------
PLATE_X = 70.0
PLATE_Y = 32.0
PLATE_Z = 6.0
CORNER_R = 5.0

SLOT_X_MIN = 19.0
SLOT_X_MAX = 35.0
SLOT_Y_MIN = -8.0
SLOT_Y_MAX = 8.0

HOLE_D = 6.0
HOLE_R = HOLE_D / 2.0
HOLE_CENTER_X = -25.0
HOLE_CENTER_Y = 0.0

# Derived dimensions
HALF_X = PLATE_X / 2.0          # 35.0
HALF_Y = PLATE_Y / 2.0          # 16.0
INNER_X = HALF_X - CORNER_R     # 30.0
INNER_Y = HALF_Y - CORNER_R     # 11.0

# ---------------------------------------------------------------------------
# Rounded rectangular plate: 70 x 32 x 6, corner radius 5 in XY
# ---------------------------------------------------------------------------
# Central horizontal band: x in [-35,35], y in [-11,11]
band_x = Part.makeBox(
    PLATE_X,
    2.0 * INNER_Y,
    PLATE_Z,
    App.Vector(-HALF_X, -INNER_Y, 0.0)
)

# Central vertical band: x in [-30,30], y in [-16,16]
band_y = Part.makeBox(
    2.0 * INNER_X,
    PLATE_Y,
    PLATE_Z,
    App.Vector(-INNER_X, -HALF_Y, 0.0)
)

body = band_x.fuse(band_y)

# Four corner cylinders, radius 5, forming the quarter-circle corner fillets
for cx in (-INNER_X, INNER_X):
    for cy in (-INNER_Y, INNER_Y):
        corner_cyl = Part.makeCylinder(
            CORNER_R,
            PLATE_Z,
            App.Vector(cx, cy, 0.0),
            App.Vector(0.0, 0.0, 1.0)
        )
        body = body.fuse(corner_cyl)

# Clean coplanar seams
body = body.removeSplitter()

# ---------------------------------------------------------------------------
# Bottle-opener cutout: through full Z, open to +X
# x in [19, 35], y in [-8, 8]
# ---------------------------------------------------------------------------
slot = Part.makeBox(
    SLOT_X_MAX - SLOT_X_MIN,
    SLOT_Y_MAX - SLOT_Y_MIN,
    PLATE_Z + 2.0,
    App.Vector(SLOT_X_MIN, SLOT_Y_MIN, -1.0)
)

# ---------------------------------------------------------------------------
# Key-ring hole: through full Z, diameter 6, centre (-25, 0)
# ---------------------------------------------------------------------------
key_hole = Part.makeCylinder(
    HOLE_R,
    PLATE_Z + 2.0,
    App.Vector(HOLE_CENTER_X, HOLE_CENTER_Y, -1.0),
    App.Vector(0.0, 0.0, 1.0)
)

# ---------------------------------------------------------------------------
# Combine and export
# ---------------------------------------------------------------------------
shape = body.cut(slot).cut(key_hole)
shape = shape.removeSplitter()

print("valid:", shape.isValid())
print("volume:", shape.Volume)
print("bbox:", shape.BoundBox)

shape.exportStl("out.stl")
