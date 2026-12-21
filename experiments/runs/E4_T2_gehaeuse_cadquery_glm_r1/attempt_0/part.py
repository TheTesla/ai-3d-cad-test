import cadquery as cq

# Parameters (mm)
L = 66.0          # outer X
W = 46.0          # outer Y
H = 26.0          # outer Z
t = 2.5           # wall / floor thickness

dome_d = 8.0      # boss outer diameter
dome_h = 18.0     # boss height (z 2.5 -> 20.5)
pilot_d = 3.2     # pilot hole diameter
pilot_depth = 10.0

slot_w = 2.0      # vent slot width (X)
slot_h = 10.0     # vent slot height (Z)
slot_z0 = 8.0     # slot bottom z
slot_xs = [-9.0, -3.0, 3.0, 9.0]

cable_w = 12.0    # cable cutout width (X)
cable_h = 6.0     # cable cutout height (Z)
cable_z0 = 2.5    # bottom of cutout (floor top)

ov = 0.5          # cut overlap margin

# 1) Base box: x [-33,33], y [-23,23], z [0,26]
base = cq.Workplane("XY").box(L, W, H, centered=(True, True, False))

# 2) Inner pocket: x [-30.5,30.5], y [-20.5,20.5], z [2.5,26] (open top)
inner = cq.Workplane("XY", origin=(0, 0, t)).box(
    L - 2 * t, W - 2 * t, H - t + ov, centered=(True, True, False)
)
result = base.cut(inner)

# 3) Four screw domes: cylinders d=8, z from 2.5 to 20.5, centers (+/-28, +/-18)
dome_r = dome_d / 2.0
dome_pts = [(28.0, 18.0), (-28.0, 18.0), (28.0, -18.0), (-28.0, -18.0)]
domes = (
    cq.Workplane("XY", origin=(0, 0, t))
    .pushPoints(dome_pts)
    .circle(dome_r)
    .extrude(dome_h)
)
result = result.union(domes)

# 4) Pilot holes: d=3.2, from dome top z=20.5 down 10 mm (z 10.5..20.5), blind
pilots = (
    cq.Workplane("XY", origin=(0, 0, t + dome_h - pilot_depth))
    .pushPoints(dome_pts)
    .circle(pilot_d / 2.0)
    .extrude(pilot_depth + ov)
)
result = result.cut(pilots)

# 5) Vent slots in front wall (y in [-23,-20.5]), through wall along Y
slots = (
    cq.Workplane("XY", origin=(0, 0, slot_z0))
    .pushPoints([(x, -W / 2.0) for x in slot_xs])
    .rect(slot_w, 2 * t + 2 * ov)
    .extrude(slot_h)
)
result = result.cut(slots)

# 6) Cable cutout in rear wall (y in [20.5,23]), x [-6,6], z [2.5,8.5]
cable = (
    cq.Workplane("XY", origin=(0, 0, cable_z0))
    .center(0, W / 2.0)
    .rect(cable_w, 2 * t + 2 * ov)
    .extrude(cable_h)
)
result = result.cut(cable)

# Sanity checks
shape = result.val()
assert shape.isValid(), "Resulting solid is not valid"
assert shape.Volume() > 0, "Resulting solid has no volume"
bb = shape.BoundingBox()
assert abs(bb.xlen - L) < 1e-6, f"X size wrong: {bb.xlen}"
assert abs(bb.ylen - W) < 1e-6, f"Y size wrong: {bb.ylen}"
assert abs(bb.zlen - H) < 1e-6, f"Z size wrong: {bb.zlen}"

cq.exporters.export(result, "out.stl")
