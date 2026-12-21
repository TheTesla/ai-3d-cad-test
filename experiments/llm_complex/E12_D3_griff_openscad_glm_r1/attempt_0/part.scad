$fn = 64;

// Parameters
base_r = 20;
base_h = 6;
stem_r = 7;
stem_z = [8, 12.5, 17, 21.5, 26];
arc_r = 5.5;
arc_center_x = 0;
arc_center_z = 26;
arc_radius = 12;
arc_steps = 13;

union() {
    // Base disc
    translate([0, 0, 0])
        cylinder(h = base_h, r = base_r, center = false);

    // Stem: chain of 5 spheres
    for (z = stem_z)
        translate([0, 0, z])
            sphere(r = stem_r);

    // Arc: chain of 13 spheres on semicircle in XZ plane
    for (i = [0 : arc_steps - 1])
        theta = i * 180 / (arc_steps - 1);
        translate([arc_center_x + arc_radius * cos(theta), 0, arc_center_z + arc_radius * sin(theta)])
            sphere(r = arc_r);
}
