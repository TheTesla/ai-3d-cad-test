from build123d import *

# Parameters (mm)
PLATE_L = 80.0      # X
PLATE_W = 40.0      # Y
PLATE_H = 8.0       # Z
BLOCK_L = 30.0      # X
BLOCK_W = 36.0      # Y
BLOCK_H = 32.0      # Z
BORE_R = 10.0       # cross bore radius (along Y)
BORE_LEN = 38.0     # y from -19 to 19
RIB_L = 12.0        # X
RIB_W = 8.0         # Y
RIB_H = 18.0        # Z
MOUNT_D = 7.0       # mounting hole diameter
MOUNT_X = 28.0

# Base plate: x [-40,40], y [-20,20], z [0,8]
plate = Box(PLATE_L, PLATE_W, PLATE_H,
            align=(Align.CENTER, Align.CENTER, Align.MIN))

# Bearing block: x [-15,15], y [-18,18], z [8,40]
block = Pos(0, 0, PLATE_H) * Box(BLOCK_L, BLOCK_W, BLOCK_H,
                                 align=(Align.CENTER, Align.CENTER, Align.MIN))

# Cross bore along Y: radius 10, axis at x=0, z=26, y from -19 to 19
bore = Pos(0, 0, 26) * Rot(90, 0, 0) * Cylinder(BORE_R, BORE_LEN,
                                                align=(Align.CENTER, Align.CENTER, Align.CENTER))

# Ribs: right x [15,27], left x [-27,-15], y [-4,4], z [8,26]
rib_right = Pos(21, 0, PLATE_H) * Box(RIB_L, RIB_W, RIB_H,
                                      align=(Align.CENTER, Align.CENTER, Align.MIN))
rib_left = Pos(-21, 0, PLATE_H) * Box(RIB_L, RIB_W, RIB_H,
                                      align=(Align.CENTER, Align.CENTER, Align.MIN))

# Mounting holes through plate: diameter 7 at (x=28, y=0) and (x=-28, y=0), z 0..8
hole_r = MOUNT_D / 2.0
hole_right = Pos(MOUNT_X, 0, PLATE_H) * Cylinder(hole_r, PLATE_H,
                                                 align=(Align.CENTER, Align.CENTER, Align.MAX))
hole_left = Pos(-MOUNT_X, 0, PLATE_H) * Cylinder(hole_r, PLATE_H,
                                                 align=(Align.CENTER, Align.CENTER, Align.MAX))

part = plate + block + rib_right + rib_left - bore - hole_right - hole_left

export_stl(part, "out.stl")
