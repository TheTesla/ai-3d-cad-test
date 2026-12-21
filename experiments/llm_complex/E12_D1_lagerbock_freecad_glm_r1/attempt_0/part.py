import FreeCAD as App
import Part

# Parameters (mm)
PLATE_L = 80.0   # X
PLATE_W = 40.0   # Y
PLATE_H = 8.0    # Z

BLOCK_L = 30.0   # X
BLOCK_W = 36.0   # Y
BLOCK_H = 32.0   # Z

BORE_R = 10.0    # cross bore radius (along Y)
BORE_Z = 26.0    # bore axis height
BORE_Y0 = -19.0
BORE_LEN = 38.0  # from y=-19 to y=19

RIB_L = 12.0     # X
RIB_W = 8.0      # Y
RIB_H = 18.0     # Z

MOUNT_D = 7.0    # mounting hole diameter (along Z)
MOUNT_X = 28.0
MOUNT_Y = 0.0

# Base plate: x in [-40,40], y in [-20,20], z in [0,8]
plate = Part.makeBox(PLATE_L, PLATE_W, PLATE_H, App.Vector(-PLATE_L / 2.0, -PLATE_W / 2.0, 0.0))

# Bearing block: x in [-15,15], y in [-18,18], z in [8,40]
block = Part.makeBox(BLOCK_L, BLOCK_W, BLOCK_H, App.Vector(-BLOCK_L / 2.0, -BLOCK_W / 2.0, PLATE_H))

# Cross bore along Y: radius 10, axis at x=0, z=26, through whole block
bore = Part.makeCylinder(BORE_R, BORE_LEN, App.Vector(0.0, BORE_Y0, BORE_Z), App.Vector(0, 1, 0))

# Reinforcement ribs: right x in [15,27], left x in [-27,-15], y in [-4,4], z in [8,26]
rib_right = Part.makeBox(RIB_L, RIB_W, RIB_H, App.Vector(15.0, -RIB_W / 2.0, PLATE_H))
rib_left = Part.makeBox(RIB_L, RIB_W, RIB_H, App.Vector(-15.0 - RIB_L, -RIB_W / 2.0, PLATE_H))

# Mounting holes along Z: diameter 7 at (x=28, y=0) and (x=-28, y=0), through plate
hole_r = MOUNT_D / 2.0
hole_right = Part.makeCylinder(hole_r, PLATE_H, App.Vector(MOUNT_X, MOUNT_Y, 0.0), App.Vector(0, 0, 1))
hole_left = Part.makeCylinder(hole_r, PLATE_H, App.Vector(-MOUNT_X, MOUNT_Y, 0.0), App.Vector(0, 0, 1))

# Fuse all solids into one body
shape = plate.fuse(block)
shape = shape.fuse(rib_right)
shape = shape.fuse(rib_left)

# Cut all holes
shape = shape.cut(bore)
shape = shape.cut(hole_right)
shape = shape.cut(hole_left)

# Cleanup coplanar seams
shape = shape.removeSplitter()

print("valid", shape.isValid(), "vol", shape.Volume)
shape.exportStl("out.stl")
