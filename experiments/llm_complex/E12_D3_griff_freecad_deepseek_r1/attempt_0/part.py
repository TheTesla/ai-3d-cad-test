import math
import FreeCAD as App
import Part

# --- Parameter (mm) ---
base_radius = 20.0
base_height = 6.0
base_z = 0.0

stem_sphere_radius = 7.0
stem_z_values = [8.0, 12.5, 17.0, 21.5, 26.0]

arc_sphere_radius = 5.5
arc_center_x = 0.0
arc_center_z = 26.0
arc_radius = 12.0
arc_angle_start_deg = 0.0
arc_angle_end_deg = 180.0
arc_angle_step_deg = 15.0

# --- Basisscheibe ---
shape = Part.makeCylinder(
    base_radius,
    base_height,
    App.Vector(0.0, 0.0, base_z),
    App.Vector(0.0, 0.0, 1.0),
)

# --- Stiel: Kette aus 5 Kugeln ---
for z in stem_z_values:
    sphere = Part.makeSphere(
        stem_sphere_radius,
        App.Vector(0.0, 0.0, z),
    )
    shape = shape.fuse(sphere)

# --- Bogen: Kette aus 13 Kugeln auf Halbkreis in XZ-Ebene ---
angle = arc_angle_start_deg
while angle <= arc_angle_end_deg + 1e-9:
    theta = math.radians(angle)
    x = arc_center_x + arc_radius * math.cos(theta)
    z = arc_center_z + arc_radius * math.sin(theta)
    sphere = Part.makeSphere(
        arc_sphere_radius,
        App.Vector(x, 0.0, z),
    )
    shape = shape.fuse(sphere)
    angle += arc_angle_step_deg

# --- Aufräumen ---
try:
    shape = shape.removeSplitter()
except Exception:
    pass

print("valid:", shape.isValid())
print("volume:", shape.Volume)
print("solids:", len(shape.Solids))
bb = shape.BoundBox
print("bbox:", bb.XLength, bb.YLength, bb.ZLength)

shape.exportStl("out.stl")
