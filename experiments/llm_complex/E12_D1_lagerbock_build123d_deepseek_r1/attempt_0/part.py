from build123d import *

# Parameter (mm)
base_x = 80.0
base_y = 40.0
base_z = 8.0

block_x = 30.0
block_y = 36.0
block_z = 32.0

bore_r = 10.0
bore_z = 26.0
bore_len = 38.0  # y von -19 bis 19

rib_x = 12.0
rib_y = 8.0
rib_z = 18.0
rib_center_x = 21.0  # rechts x in [15,27], links [-27,-15]

hole_r = 3.5
hole_x = 28.0
hole_len = 10.0

# Grundplatte
base = Box(
    base_x,
    base_y,
    base_z,
    align=(Align.CENTER, Align.CENTER, Align.MIN),
)

# Lagerblock
block = Pos(0, 0, base_z) * Box(
    block_x,
    block_y,
    block_z,
    align=(Align.CENTER, Align.CENTER, Align.MIN),
)

# Verstärkungsrippen rechts und links
rib_right = Pos(rib_center_x, 0, base_z) * Box(
    rib_x,
    rib_y,
    rib_z,
    align=(Align.CENTER, Align.CENTER, Align.MIN),
)
rib_left = Pos(-rib_center_x, 0, base_z) * Box(
    rib_x,
    rib_y,
    rib_z,
    align=(Align.CENTER, Align.CENTER, Align.MIN),
)

# Querbohrung entlang Y durch den Lagerblock
bore = (
    Pos(0, 0, bore_z)
    * Rot(90, 0, 0)
    * Cylinder(bore_r, bore_len)
)

# Montagebohrungen entlang Z durch die Grundplatte
hole_right = Pos(hole_x, 0, base_z / 2) * Cylinder(hole_r, hole_len)
hole_left = Pos(-hole_x, 0, base_z / 2) * Cylinder(hole_r, hole_len)

# Zusammensetzen und subtrahieren
part = base + block + rib_right + rib_left - bore - hole_right - hole_left

export_stl(part, "out.stl")
