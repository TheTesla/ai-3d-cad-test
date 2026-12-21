import FreeCAD as App
import Part

# ---------------- Parameters (mm) ----------------
PLATE_LX = 70.0          # X extent: x in [-35, 35]
PLATE_LY = 32.0          # Y extent: y in [-16, 16]
PLATE_LZ = 6.0           # Z extent: z in [0, 6]
CORNER_R = 5.0           # vertical corner fillet radius (XY plane)

OPENER_X0 = 19.0         # opener cutout: x in [19, 35], open to +X
OPENER_Y0 = -8.0         # opener cutout: y in [-8, 8]
OPENER_LY = 16.0

HOLE_D = 6.0             # keyring through-hole diameter
HOLE_X = -25.0           # hole centre x
HOLE_Y = 0.0             # hole centre y

OUT_FILE = "out.stl"

# ---------------- Build ----------------
# Base plate: corner at (-35, -16, 0), size 70 x 32 x 6
plate = Part.makeBox(PLATE_LX, PLATE_LY, PLATE_LZ,
                     App.Vector(-PLATE_LX / 2.0, -PLATE_LY / 2.0, 0.0))

# Round the four vertical edges (XY-plane corners) with radius 5.
# Edge indices of a Part.makeBox: 0..3 bottom edges, 4..7 vertical edges,
# 8..11 top edges. Vertical edges are indices 4,5,6,7.
edges = []
for e in plate.Edges:
    v0 = e.Vertexes[0].Point
    v1 = e.Vertexes[1].Point
    # vertical edge: same x,y at both ends, differing only in z
    if (abs(v0.x - v1.x) < 1e-9 and abs(v0.y - v1.y) < 1e-9
            and abs(v0.z - v1.z) > 1e-9):
        edges.append(e)

assert len(edges) == 4, "expected 4 vertical edges, found %d" % len(edges)

plate = plate.makeFillet(CORNER_R, edges)

# Opener cutout: rectangular slot through full thickness, open to +X.
# Box from x=19 to x=35 (extends to the +X face), y in [-8, 8], z through.
opener_cut = Part.makeBox(PLATE_LX / 2.0 - OPENER_X0 + 1.0, OPENER_LY, PLATE_LZ,
                          App.Vector(OPENER_X0, OPENER_Y0, 0.0))

# Keyring through-hole along Z, diameter 6, centre (-25, 0)
hole = Part.makeCylinder(HOLE_D / 2.0, PLATE_LZ * 3.0,
                         App.Vector(HOLE_X, HOLE_Y, -PLATE_LZ),
                         App.Vector(0, 0, 1))

shape = plate.cut(opener_cut)
shape = shape.cut(hole)
shape = shape.removeSplitter()

# ---------------- Validate ----------------
assert shape.isValid(), "resulting shape is not valid"
assert len(shape.Solids) == 1, "expected a single solid"
bb = shape.BoundBox
print("BoundBox: X %.3f..%.3f  Y %.3f..%.3f  Z %.3f..%.3f"
      % (bb.XMin, bb.XMax, bb.YMin, bb.YMax, bb.ZMin, bb.ZMax))
print("Volume: %.3f mm^3" % shape.Volume)

# ---------------- Export ----------------
shape.exportStl(OUT_FILE)
print("exported", OUT_FILE)
