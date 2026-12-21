import FreeCAD as App
import Part

# ---------------- Parameters (mm) ----------------
PLATE_X = 40.0          # plate length along X
PLATE_Y = 30.0          # plate width along Y
PLATE_Z = 4.0           # plate thickness along Z
PLATE_X_MIN = -20.0     # plate x range [-20, 20]
PLATE_Y_MIN = -15.0     # plate y range [-15, 15]

RING_OUTER_R = 15.0     # clamp ring outer radius
RING_INNER_R = 10.0     # clamp ring inner radius (bore stays free)
RING_LEN = 16.0         # ring length along Y
RING_CENTER_X = 0.0     # ring axis passes through x=0
RING_CENTER_Z = 18.0    # ring axis at z=18
RING_Y_MIN = -8.0       # ring y range [-8, 8]

HOLE_D = 4.5            # mounting hole diameter
HOLE_X = 15.0           # hole positions along X
HOLE_Y = 0.0            # hole positions along Y

# ---------------- Plate ----------------
# makeBox places corner at given vector
plate = Part.makeBox(PLATE_X, PLATE_Y, PLATE_Z,
                     App.Vector(PLATE_X_MIN, PLATE_Y_MIN, 0.0))

# ---------------- Clamp ring (hollow cylinder, axis along Y) ----------------
# Build cylinders along Z, then rotate 90 deg about X so axis points along +Y
ring_outer = Part.makeCylinder(RING_OUTER_R, RING_LEN,
                               App.Vector(0, 0, 0), App.Vector(0, 0, 1))
ring_inner = Part.makeCylinder(RING_INNER_R, RING_LEN,
                               App.Vector(0, 0, 0), App.Vector(0, 0, 1))
# rotate about X by +90: Z-axis -> -Y? Verify: rotating vector (0,0,1) about X
# axis (1,0,0) by +90 deg gives (0,-1,0). So cylinder extends along -Y.
# We want it to extend along +Y from y=-8, so rotate by -90 instead:
# rotating (0,0,1) about (1,0,0) by -90 gives (0,1,0). Correct.
ring_outer.rotate(App.Vector(0, 0, 0), App.Vector(1, 0, 0), -90)
ring_inner.rotate(App.Vector(0, 0, 0), App.Vector(1, 0, 0), -90)
# After rotation about X by -90: cylinder extends along +Y from origin, axis along Y.
# Translate so axis is at (x=0, z=18), y centered at 0 (y in [-8, 8])
ring_outer.translate(App.Vector(RING_CENTER_X, RING_Y_MIN, RING_CENTER_Z))
ring_inner.translate(App.Vector(RING_CENTER_X, RING_Y_MIN, RING_CENTER_Z))

ring = ring_outer.cut(ring_inner)

# ---------------- Fuse plate and ring ----------------
# Ring lowest point: z = 18 - 15 = 3 -> overlaps plate by 1 mm (plate top z=4)
shape = plate.fuse(ring)

# ---------------- Mounting holes (through plate along Z) ----------------
hole1 = Part.makeCylinder(HOLE_D / 2.0, PLATE_Z + 2.0,
                          App.Vector(HOLE_X, HOLE_Y, -1.0), App.Vector(0, 0, 1))
hole2 = Part.makeCylinder(HOLE_D / 2.0, PLATE_Z + 2.0,
                          App.Vector(-HOLE_X, HOLE_Y, -1.0), App.Vector(0, 0, 1))
shape = shape.cut(hole1).cut(hole2)

# ---------------- Cleanup and validation ----------------
shape = shape.removeSplitter()
assert shape.isValid(), "Resulting shape is not valid"
assert len(shape.Solids) == 1, "Expected a single connected solid"

print("valid:", shape.isValid(), "volume:", shape.Volume)
bb = shape.BoundBox
print("bbox: X[%.3f, %.3f] Y[%.3f, %.3f] Z[%.3f, %.3f]" %
      (bb.XMin, bb.XMax, bb.YMin, bb.YMax, bb.ZMin, bb.ZMax))

# ---------------- Export ----------------
shape.exportStl("out.stl")
