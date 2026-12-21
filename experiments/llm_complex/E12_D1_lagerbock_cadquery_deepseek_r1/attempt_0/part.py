import cadquery as cq

# ---------------- Parameter (mm) ----------------
BASE_L = 80.0          # X
BASE_W = 40.0          # Y
BASE_H = 8.0           # Z

BLOCK_L = 30.0         # X
BLOCK_W = 36.0         # Y
BLOCK_H = 32.0         # Z

RIB_L = 12.0           # X
RIB_W = 8.0            # Y
RIB_H = 18.0           # Z

CROSS_R = 10.0         # Radius Querbohrung
CROSS_Z = 26.0         # Achshoehe Z
CROSS_LEN = 38.0       # y von -19 bis 19

MOUNT_D = 7.0          # Montagebohrung Durchmesser
MOUNT_R = MOUNT_D / 2.0
MOUNT_X = 28.0
MOUNT_Y = 0.0

# ---------------- Grundplatte ----------------
base = cq.Solid.makeBox(
    BASE_L, BASE_W, BASE_H,
    cq.Vector(-BASE_L / 2.0, -BASE_W / 2.0, 0.0)
)

# Montagebohrungen durch die Grundplatte (z = 0 .. 8)
for sign in (-1.0, 1.0):
    hole = cq.Solid.makeCylinder(
        MOUNT_R,
        BASE_H + 2.0,
        cq.Vector(sign * MOUNT_X, MOUNT_Y, -1.0),
        cq.Vector(0.0, 0.0, 1.0)
    )
    base = base.cut(hole)

# ---------------- Lagerblock ----------------
block = cq.Solid.makeBox(
    BLOCK_L, BLOCK_W, BLOCK_H,
    cq.Vector(-BLOCK_L / 2.0, -BLOCK_W / 2.0, BASE_H)
)

# Querbohrung entlang Y, Achse durch x=0, z=26
cross_hole = cq.Solid.makeCylinder(
    CROSS_R,
    CROSS_LEN,
    cq.Vector(0.0, -CROSS_LEN / 2.0, CROSS_Z),
    cq.Vector(0.0, 1.0, 0.0)
)
block = block.cut(cross_hole)

# ---------------- Verstaerkungsrippen ----------------
rib_right = cq.Solid.makeBox(
    RIB_L, RIB_W, RIB_H,
    cq.Vector(BLOCK_L / 2.0, -RIB_W / 2.0, BASE_H)
)

rib_left = cq.Solid.makeBox(
    RIB_L, RIB_W, RIB_H,
    cq.Vector(-BLOCK_L / 2.0 - RIB_L, -RIB_W / 2.0, BASE_H)
)

# ---------------- Zusammenfuehren ----------------
result = base.fuse(block)
result = result.fuse(rib_right)
result = result.fuse(rib_left)

# ---------------- Export ----------------
cq.exporters.export(result, "out.stl")
