import os
import solidcraft as sc

# ---------------- Parameters (mm) ----------------
PLATE_LX = 70.0          # X extent
PLATE_WY = 32.0          # Y extent
PLATE_HZ = 6.0           # Z extent
X_MIN, X_MAX = -35.0, 35.0
Y_MIN, Y_MAX = -16.0, 16.0
CORNER_R = 5.0           # vertical corner fillet radius

OPENER_X0 = 19.0         # opener cutout: x in [19,35], y in [-8,8], through Z, open to +X
OPENER_Y0 = -8.0
OPENER_Y1 = 8.0

RING_D = 6.0             # keyring through-hole diameter
RING_X = -25.0
RING_Y = 0.0

OUT_FILE = "out.stl"

with sc.session() as d:
    # Base plate: x in [-35,35], y in [-16,16], z in [0,6]
    d.cmd.solid.box(
        length=PLATE_LX,
        width=PLATE_WY,
        height=PLATE_HZ,
        corner=[X_MIN, Y_MIN, 0.0],
        body_name="Part",
    )

    # Round the four vertical corners (edges along Z at the outer corners).
    # Give a point along each vertical edge (midpoint in Z) instead of the corner vertex.
    d.cmd.solid.fillet(
        edges=[
            [X_MAX, Y_MAX, PLATE_HZ / 2.0],
            [X_MIN, Y_MAX, PLATE_HZ / 2.0],
            [X_MIN, Y_MIN, PLATE_HZ / 2.0],
            [X_MAX, Y_MIN, PLATE_HZ / 2.0],
        ],
        radius=CORNER_R,
    )

    # Bottle opener cutout: rectangular pocket through full thickness, open to +X side.
    # Cut box spanning x in [19, 35+margin], y in [-8,8], z in [0,6].
    cut_margin = 5.0  # extend beyond +X face so the pocket is open to +X
    d.cmd.solid.box(
        length=(X_MAX + cut_margin) - OPENER_X0,
        width=OPENER_Y1 - OPENER_Y0,
        height=PLATE_HZ,
        corner=[OPENER_X0, OPENER_Y0, 0.0],
        body_name="OpenerCut",
    )
    d.cmd.solid.combine(target="Part", tools=["OpenerCut"], operation="cut")

    # Keyring through-hole: diameter 6, center (x=-25, y=0), along Z
    d.cmd.solid.hole(
        position=[RING_X, RING_Y, PLATE_HZ],
        diameter=RING_D,
        targets=["Part"],
    )

    # Export STL
    d.call("file.export", path=os.path.abspath(OUT_FILE), format="stl")
