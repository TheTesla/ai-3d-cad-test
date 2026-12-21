import math

import FreeCAD as App
import Part

# ---------------- Parameters (mm) ----------------
BASE_RADIUS = 20.0
BASE_HEIGHT = 6.0

STEM_RADIUS = 7.0
STEM_Z = [8.0, 12.5, 17.0, 21.5, 26.0]

ARC_RADIUS = 5.5
ARC_CENTER_X = 0.0
ARC_CENTER_Z = 26.0
ARC_R = 12.0
ARC_STEPS = 13  # theta = 0..180 deg in 15 deg steps

OUTPUT_FILE = "out.stl"

# ---------------- Build ----------------
# Base disc: cylinder radius 20, height 6, z from 0 to 6, centered at (0,0)
base = Part.makeCylinder(BASE_RADIUS, BASE_HEIGHT, App.Vector(0, 0, 0), App.Vector(0, 0, 1))

# Stem: chain of 5 overlapping spheres radius 7 at x=0, y=0
solids = [base]
for z in STEM_Z:
    solids.append(Part.makeSphere(STEM_RADIUS, App.Vector(0, 0, z)))

# Arc: chain of 13 spheres radius 5.5 on a half circle in XZ plane (y=0)
# centered at (0, 26) with radius 12: theta = 0, 15, ..., 180 deg
for i in range(ARC_STEPS):
    theta = math.radians(i * 15.0)
    x = ARC_CENTER_X + ARC_R * math.cos(theta)
    z = ARC_CENTER_Z + ARC_R * math.sin(theta)
    solids.append(Part.makeSphere(ARC_RADIUS, App.Vector(x, 0, z)))

# Fuse everything into a single connected solid
shape = solids[0]
for s in solids[1:]:
    shape = shape.fuse(s)

# Cleanup coplanar seams
shape = shape.removeSplitter()

# ---------------- Validate ----------------
assert shape.isValid(), "Resulting shape is not valid"
assert len(shape.Solids) == 1, "Expected a single solid, got %d" % len(shape.Solids)

bb = shape.BoundBox
print("valid", shape.isValid(), "vol", shape.Volume)
print("bbox", bb.XLength, bb.YLength, bb.ZLength)

# ---------------- Export ----------------
shape.exportStl(OUTPUT_FILE)
