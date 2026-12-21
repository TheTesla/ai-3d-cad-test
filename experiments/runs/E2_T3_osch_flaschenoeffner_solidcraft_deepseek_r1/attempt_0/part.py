import os
import solidcraft as sc

# Parameter (mm)
L = 70.0                 # X-Gesamtlänge
W = 32.0                 # Y-Gesamtbreite
T = 6.0                  # Z-Dicke
CORNER_R = 5.0           # Eckenradius in XY
X_MIN = -L / 2.0         # -35
Y_MIN = -W / 2.0         # -16
Z_MIN = 0.0

# Flaschenöffner-Aussparung, offen zur +X-Seite
SLOT_X0 = 19.0
SLOT_HALF_Y = 8.0
SLOT_X_EXT = 5.0         # Überstand über +X für sauberen Schnitt
SLOT_Z_EXT = 1.0         # Überstand in Z für sauberen Durchgang

# Schlüsselringloch
HOLE_D = 6.0
HOLE_X = -25.0
HOLE_Y = 0.0

with sc.session() as d:
    # Grundplatte: x in [-35,35], y in [-16,16], z in [0,6]
    d.cmd.solid.box(
        length=L,
        width=W,
        height=T,
        corner=[X_MIN, Y_MIN, Z_MIN],
        body_name="Part",
    )

    # Vier vertikale Außenkanten mit Radius 5 runden
    z_mid = Z_MIN + T / 2.0
    d.cmd.solid.fillet(
        edges=[
            [X_MIN, Y_MIN, z_mid],
            [X_MIN + L, Y_MIN, z_mid],
            [X_MIN + L, Y_MIN + W, z_mid],
            [X_MIN, Y_MIN + W, z_mid],
        ],
        radius=CORNER_R,
    )

    # Rechteckige Aussparung durch volle Dicke, offen zu +X
    x_end = X_MIN + L
    slot_len = (x_end + SLOT_X_EXT) - SLOT_X0
    slot_height = T + 2.0 * SLOT_Z_EXT
    d.cmd.solid.box(
        length=slot_len,
        width=2.0 * SLOT_HALF_Y,
        height=slot_height,
        corner=[SLOT_X0, -SLOT_HALF_Y, Z_MIN - SLOT_Z_EXT],
        body_name="SlotTool",
    )
    d.cmd.solid.combine(target="Part", tools=["SlotTool"], operation="cut")

    # Durchgangsloch entlang Z, Durchmesser 6, Zentrum (-25, 0)
    d.cmd.solid.hole(
        position=[HOLE_X, HOLE_Y, Z_MIN + T],
        diameter=HOLE_D,
        targets=["Part"],
    )

    # Export
    d.call("file.export", path=os.path.abspath("out.stl"), format="stl")
