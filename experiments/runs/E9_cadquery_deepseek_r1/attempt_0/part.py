"""
Desk Cable & Pen Dock
Parametric CAD model for FDM printing (PLA/PETG).
CadQuery 2.8.0 headless script. Running this script writes out.stl.
"""

import cadquery as cq

# ----------------------------
# Parameters (all dimensions in mm)
# ----------------------------
base_w = 150.0
base_d = 80.0
base_h = 6.0
base_r = 6.0

# Pen / cable cup
cup_x = -48.0
cup_y = 0.0
cup_od = 48.0
cup_id = 42.0
cup_h = 80.0          # total height from z=0
cup_wall = (cup_od - cup_id) / 2.0

# Cable comb block
cable_x = 25.0
cable_y = -15.0
cable_w = 35.0        # x dimension
cable_d = 20.0        # y dimension
cable_h = 35.0        # height above base top
slot_w = 4.0
slot_floor = 12.0     # solid material above base top below slot floor
slot_xs = [15.0, 25.0, 35.0]

# Small tray for paperclips / sticky notes
tray_x = 55.0
tray_y = 15.0
tray_w = 30.0
tray_d = 30.0
tray_h = 15.0         # height above base top
tray_wall = 3.0
tray_floor = 5.0      # material above base top at tray bottom

# ----------------------------
# Build base
# ----------------------------
result = (
    cq.Workplane("XY")
    .rect(base_w, base_d)
    .extrude(base_h)
    .edges("|Z")
    .fillet(base_r)
)

# ----------------------------
# Pen / cable cup
# ----------------------------
cup_outer = (
    cq.Workplane("XY")
    .center(cup_x, cup_y)
    .circle(cup_od / 2.0)
    .extrude(cup_h)
)
result = result.union(cup_outer)

cup_inner = (
    cq.Workplane("XY")
    .workplane(offset=base_h)
    .center(cup_x, cup_y)
    .circle(cup_id / 2.0)
    .extrude(cup_h - base_h + 1.0)
)
result = result.cut(cup_inner)

# ----------------------------
# Cable comb block
# ----------------------------
cable_block = (
    cq.Workplane("XY")
    .workplane(offset=base_h)
    .center(cable_x, cable_y)
    .rect(cable_w, cable_d)
    .extrude(cable_h)
)
result = result.union(cable_block)

for sx in slot_xs:
    slot = (
        cq.Workplane("XY")
        .workplane(offset=base_h + slot_floor)
        .center(sx, cable_y)
        .rect(slot_w, cable_d + 2.0)
        .extrude(cable_h - slot_floor + 1.0)
    )
    result = result.cut(slot)

# ----------------------------
# Small tray
# ----------------------------
tray_block = (
    cq.Workplane("XY")
    .workplane(offset=base_h)
    .center(tray_x, tray_y)
    .rect(tray_w, tray_d)
    .extrude(tray_h)
)
result = result.union(tray_block)

tray_cut = (
    cq.Workplane("XY")
    .workplane(offset=base_h + tray_floor)
    .center(tray_x, tray_y)
    .rect(tray_w - 2.0 * tray_wall, tray_d - 2.0 * tray_wall)
    .extrude(tray_h - tray_floor + 1.0)
)
result = result.cut(tray_cut)

# ----------------------------
# Export
# ----------------------------
cq.exporters.export(result, "out.stl")
