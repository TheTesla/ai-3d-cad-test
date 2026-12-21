import math
import cadquery as cq

# Parametrische Maße in mm
base_radius = 20.0
base_height = 6.0

stem_sphere_radius = 7.0
stem_centers_z = [8.0, 12.5, 17.0, 21.5, 26.0]

arc_sphere_radius = 5.5
arc_center_x = 0.0
arc_center_z = 26.0
arc_path_radius = 12.0
arc_angles_deg = [15.0 * i for i in range(13)]

# Basisscheibe: Zylinder von z=0 bis z=6
result = cq.Solid.makeCylinder(
    base_radius,
    base_height,
    pnt=cq.Vector(0.0, 0.0, 0.0),
    dir=cq.Vector(0.0, 0.0, 1.0),
)

# Senkrechter Stiel aus 5 überlappenden Kugeln
for z in stem_centers_z:
    sphere = cq.Solid.makeSphere(
        stem_sphere_radius,
        pnt=cq.Vector(0.0, 0.0, z),
    )
    result = result.fuse(sphere)

# Bogen aus 13 überlappenden Kugeln in der XZ-Ebene
for angle_deg in arc_angles_deg:
    theta = math.radians(angle_deg)
    x = arc_center_x + arc_path_radius * math.cos(theta)
    z = arc_center_z + arc_path_radius * math.sin(theta)
    sphere = cq.Solid.makeSphere(
        arc_sphere_radius,
        pnt=cq.Vector(x, 0.0, z),
    )
    result = result.fuse(sphere)

result = result.clean()

cq.exporters.export(result, "out.stl", tolerance=0.01, angularTolerance=0.1)
