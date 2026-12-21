$fn = 64;

// Parametric dimensions (mm)
base_radius = 20;
base_height = 6;

stem_sphere_radius = 7;
stem_z_start = 8;
stem_z_step = 4.5;
stem_count = 5;

arch_sphere_radius = 5.5;
arch_radius = 12;
arch_center_z = 26;
arch_count = 13;
arch_angle_step = 15;

union() {
    // Base disc: z = 0..6, centered at (0,0)
    cylinder(h = base_height, r = base_radius, center = false);

    // Vertical stem as overlapping spheres
    for (i = [0 : stem_count - 1])
        translate([0, 0, stem_z_start + i * stem_z_step])
            sphere(r = stem_sphere_radius);

    // Semicircular arch of overlapping spheres in XZ plane (y=0)
    for (i = [0 : arch_count - 1])
        translate([
            arch_radius * cos(i * arch_angle_step),
            0,
            arch_center_z + arch_radius * sin(i * arch_angle_step)
        ])
            sphere(r = arch_sphere_radius);
}
