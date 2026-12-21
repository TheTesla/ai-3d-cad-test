import cadquery as cq

# Parameters (mm)
L = 70.0          # total length in X
W = 32.0          # width in Y
H = 6.0           # thickness in Z
R_CORNER = 5.0    # corner radius in XY plane
OPEN_X0 = 19.0    # opener cutout start x
OPEN_Y = 16.0     # opener cutout width (y in [-8, 8])
HOLE_D = 6.0      # keyring hole diameter
HOLE_X = -25.0    # keyring hole center x
HOLE_Y = 0.0      # keyring hole center y

# 1) Base plate: x in [-35,35], y in [-16,16], z in [0,6]
base = cq.Workplane("XY").box(L, W, H, centered=(True, True, False))

# 2) Fillet all four vertical edges with radius 5
base = base.edges("|Z").fillet(R_CORNER)

# 3) Opener cutout: through full thickness, open to +X side
#    x in [19, 35] (extend beyond edge to 40 for clean cut), y in [-8, 8]
cutout = (
    cq.Workplane("XY")
    .box(40.0 - OPEN_X0, OPEN_Y, H, centered=(True, True, False))
    .translate(((40.0 + OPEN_X0) / 2.0, 0.0, 0.0))
)
result = base.cut(cutout)

# 4) Keyring hole: through hole along Z, diameter 6, center (-25, 0)
result = (
    result.faces(">Z")
    .workplane()
    .pushPoints([(HOLE_X, HOLE_Y)])
    .hole(HOLE_D)
)

# Validate: single solid, valid shape
solid = result.val()
assert solid.isValid(), "Resulting shape is not valid"
assert len(result.solids().vals()) == 1, "Expected exactly one solid"

# Export
cq.exporters.export(result, "out.stl")
cq.exporters.export(result, "out.step")
