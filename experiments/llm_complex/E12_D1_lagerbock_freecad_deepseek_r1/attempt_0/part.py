import FreeCAD as App
import Part

# ---- Parameters (mm) ----
# Basisplatte
base_len_x = 80.0
base_len_y = 40.0
base_h = 8.0
base_x0 = -40.0
base_y0 = -20.0
base_z0 = 0.0

# Lagerblock
block_x = 30.0
block_y = 36.0
block_z = 32.0
block_x0 = -15.0
block_y0 = -18.0
block_z0 = 8.0

# Querbohrung entlang Y
bore_r = 10.0
bore_len = 38.0
bore_y0 = -19.0
bore_axis_x = 0.0
bore_axis_z = 26.0

# Verstärkungsrippen
rib_x = 12.0
rib_y = 8.0
rib_z = 18.0
rib_y0 = -4.0
rib_z0 = 8.0
rib_right_x0 = 15.0
rib_left_x0 = -27.0

# Montagebohrungen
mount_r = 3.5
mount_xs = (28.0, -28.0)
mount_y = 0.0
mount_z0 = 0.0
mount_h = base_h

# ---- Solid construction ----
base = Part.makeBox(
    base_len_x, base_len_y, base_h,
    App.Vector(base_x0, base_y0, base_z0)
)

block = Part.makeBox(
    block_x, block_y, block_z,
    App.Vector(block_x0, block_y0, block_z0)
)

rib_right = Part.makeBox(
    rib_x, rib_y, rib_z,
    App.Vector(rib_right_x0, rib_y0, rib_z0)
)

rib_left = Part.makeBox(
    rib_x, rib_y, rib_z,
    App.Vector(rib_left_x0, rib_y0, rib_z0)
)

shape = base.fuse(block).fuse(rib_right).fuse(rib_left)

# Querbohrung durch den gesamten Lagerblock
bore = Part.makeCylinder(
    bore_r, bore_len,
    App.Vector(bore_axis_x, bore_y0, bore_axis_z),
    App.Vector(0, 1, 0)
)
shape = shape.cut(bore)

# Montagebohrungen durch die Grundplatte
for x in mount_xs:
    hole = Part.makeCylinder(
        mount_r, mount_h,
        App.Vector(x, mount_y, mount_z0),
        App.Vector(0, 0, 1)
    )
    shape = shape.cut(hole)

shape = shape.removeSplitter()

print("Valid:", shape.isValid())
print("Volume:", shape.Volume)

if not shape.isValid():
    raise RuntimeError("Generated shape is invalid")

shape.exportStl("out.stl")
