import cadquery as cq

# Parameters (mm)
PLATE_L = 80.0      # X
PLATE_W = 40.0      # Y
PLATE_H = 8.0       # Z

BLOCK_L = 30.0      # X
BLOCK_W = 36.0      # Y
BLOCK_H = 32.0      # Z (from z=8 to z=40)

BORE_R = 10.0       # cross bore radius (along Y)
BORE_Z = 26.0       # bore axis height
BORE_Y = 19.0       # bore extends beyond block faces (y -19..19)

RIB_L = 12.0        # rib X
RIB_W = 8.0         # rib Y
RIB_H = 18.0        # rib Z (z=8..26)

MOUNT_D = 7.0       # mounting hole diameter
MOUNT_X = 28.0      # mounting hole X positions (+/-)

# Base plate: x[-40,40], y[-20,20], z[0,8]
plate = cq.Workplane("XY").box(PLATE_L, PLATE_W, PLATE_H, centered=(True, True, False))

# Bearing block: x[-15,15], y[-18,18], z[8,40]
block = (
    cq.Workplane("XY")
    .workplane(offset=PLATE_H)
    .box(BLOCK_L, BLOCK_W, BLOCK_H, centered=(True, True, False))
)

# Ribs: right x[15,27], left x[-27,-15], y[-4,4], z[8,26]
rib_right = (
    cq.Workplane("XY")
    .workplane(offset=PLATE_H)
    .center((15.0 + 27.0) / 2.0, 0.0)
    .box(RIB_L, RIB_W, RIB_H, centered=(True, True, False))
)
rib_left = (
    cq.Workplane("XY")
    .workplane(offset=PLATE_H)
    .center(-(15.0 + 27.0) / 2.0, 0.0)
    .box(RIB_L, RIB_W, RIB_H, centered=(True, True, False))
)

# Fuse into single solid
result = plate.union(block).union(rib_right).union(rib_left)

# Cross bore along Y: radius 10, axis at x=0, z=26, through y=-19..19
bore = cq.Solid.makeCylinder(
    BORE_R,
    2.0 * BORE_Y,
    pnt=cq.Vector(0.0, -BORE_Y, BORE_Z),
    dir=cq.Vector(0.0, 1.0, 0.0),
)
result = result.cut(cq.Workplane(obj=bore))

# Mounting holes through plate: d=7 at (+/-28, 0), z=0..8
result = (
    result.faces(">Z")
    .workplane(centerOption="CenterOfBoundBox")
    .pushPoints([(MOUNT_X, 0.0), (-MOUNT_X, 0.0)])
    .hole(MOUNT_D)
)

cq.exporters.export(result, "out.stl")
