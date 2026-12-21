from build123d import *
import math

# Parameters (mm)
base_radius = 20.0
base_height = 6.0

stem_radius = 7.0
stem_center_z = [8.0, 12.5, 17.0, 21.5, 26.0]

arch_radius = 5.5
arch_center_x = 0.0
arch_center_z = 26.0
arch_path_radius = 12.0
arch_angles_deg = [i * 15.0 for i in range(13)]

with BuildPart() as part_builder:
    # Base disc: z from 0 to 6
    Cylinder(
        base_radius,
        base_height,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
    )

    # Vertical stem: overlapping spheres
    for z in stem_center_z:
        with Locations((0.0, 0.0, z)):
            Sphere(stem_radius)

    # Semicircular arch: overlapping spheres in XZ plane
    for angle_deg in arch_angles_deg:
        theta = math.radians(angle_deg)
        x = arch_center_x + arch_path_radius * math.cos(theta)
        z = arch_center_z + arch_path_radius * math.sin(theta)
        with Locations((x, 0.0, z)):
            Sphere(arch_radius)

export_stl(part_builder.part, "out.stl")
