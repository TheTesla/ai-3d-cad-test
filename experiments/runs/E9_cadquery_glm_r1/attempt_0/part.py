# -*- coding: utf-8 -*-
"""
Desk Cable Saddle with Snap Clip (Open Source Hardware)
Parametric CadQuery model. Exports out.stl when run headless.

Run: .venv/bin/python part.py
"""

import cadquery as cq

# ---------------- Parameters (mm) ----------------
# Saddle (cable channel)
saddle_width = 30.0        # X width of the saddle
saddle_depth = 12.0        # Y depth of the saddle
saddle_wall = 3.0          # wall thickness of the channel
saddle_height = 14.0       # total height of the saddle body
channel_inner_w = 18.0     # inner width of cable channel (fits 2-3 cables)
channel_inner_d = 8.0      # inner depth of cable channel

# Clip (desk edge clamp)
clip_arm_len = 22.0        # length of the horizontal arm under the desk
clip_arm_th = 4.0          # thickness of the horizontal arm
clip_wall = 4.0            # vertical wall thickness of the clip
clip_gap = 22.0            # gap for desk edge thickness (adjust to desk)
clip_height = 18.0         # height of the clip vertical wall
clip_finger_h = 10.0       # height of the finger tab on the clip
clip_finger_w = 20.0       # width of the finger tab
clip_finger_t = 4.0        # thickness of the finger tab

# Fillets
edge_fillet = 2.0          # fillet on outer vertical edges

# ---------------- Build ----------------
# Saddle: U-shaped channel sitting on top of the clip
saddle = (
    cq.Workplane("XY")
    .box(saddle_width, saddle_depth, saddle_height, centered=(True, True, False))
)

# Cut the cable channel from the top
channel = (
    cq.Workplane("XY")
    .workplane(offset=saddle_height - channel_inner_d)
    .center(0, 0)
    .box(channel_inner_w, saddle_depth + 2.0, channel_inner_d + 1.0,
         centered=(True, True, False))
)
saddle = saddle.cut(channel)

# Clip: L-shaped clamp that hooks over a desk edge
# Vertical wall (goes up from z=0)
clip_wall_solid = (
    cq.Workplane("XY")
    .box(clip_wall, saddle_depth, clip_height, centered=(False, True, False))
)

# Horizontal arm (under the desk, extends in +X)
clip_arm = (
    cq.Workplane("XY")
    .box(clip_arm_len, saddle_depth, clip_arm_th, centered=(False, True, False))
    .translate((clip_wall, 0, 0))
)

# Finger tab on top of the vertical wall for easy removal
finger_tab = (
    cq.Workplane("XY")
    .box(clip_finger_t, clip_finger_w, clip_finger_h, centered=(False, True, False))
    .translate((-clip_finger_t, (saddle_depth - clip_finger_w) / 2.0, clip_height))
)

# Combine clip parts
clip = clip_wall_solid.union(clip_arm).union(finger_tab)

# Position saddle on top of the clip wall
saddle = saddle.translate((clip_wall + saddle_width / 2.0, 0, clip_height))

# Union everything into a single solid
result = clip.union(saddle)

# Fillet outer vertical edges for printability and looks
result = result.edges("|Z").fillet(edge_fillet)

# Export
cq.exporters.export(result, "out.stl")
