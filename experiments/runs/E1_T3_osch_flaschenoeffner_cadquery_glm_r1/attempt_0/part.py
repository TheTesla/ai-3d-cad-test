import cadquery as cq

# Parameters (mm)
LENGTH = 70.0        # X extent: [-35, 35]
WIDTH = 32.0         # Y extent: [-16, 16]
THICKNESS = 6.0      # Z extent: [0, 6]
CORNER_R = 5.0       # vertical corner fillet radius
OPENER_X0 = 19.0     # opener cutout: x in [19, 35]
OPENER_Y0 = -8.0     # opener cutout: y in [-8, 8]
OPENER_Y1 = 8.0
RING_D = 6.0         # keyring hole diameter
RING_X = -25.0       # keyring hole center
RING_Y = 0.0

# Base plate: 70 x 32 x 6, sitting on z=0, centered in X/Y
plate = cq.Workplane("XY").box(LENGTH, WIDTH, THICKNESS, centered=(True, True, False))

# Round the four vertical corners (edges parallel to Z) with radius 5
plate = plate.edges("|Z").fillet(CORNER_R)

# Bottle opener cutout: rectangular slot through full thickness, open to +X side
# x in [19, 35], y in [-8, 8], full Z depth
opener_cut = (
    cq.Workplane("XY")
    .center((OPENER_X0 + LENGTH / 2.0) / 2.0, (OPENER_Y0 + OPENER_Y1) / 2.0)
    .rect(LENGTH / 2.0 - OPENER_X0, OPENER_Y1 - OPENER_Y0)
    .extrude(THICKNESS)
)
plate = plate.cut(opener_cut)

# Keyring through-hole: diameter 6 at (x=-25, y=0)
plate = (
    plate.faces(">Z")
    .workplane(centerOption="CenterOfBoundBox")
    .center(RING_X, RING_Y)
    .hole(RING_D)
)

result = plate

cq.exporters.export(result, "out.stl")
