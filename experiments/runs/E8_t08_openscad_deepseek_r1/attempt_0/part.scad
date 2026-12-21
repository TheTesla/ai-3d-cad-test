$fn = 64;

// Parametrische Maße (mm)
plate_x = 40;
plate_y = 30;
plate_z = 4;

ring_center_z = 18;
ring_outer_r  = 15;
ring_inner_r  = 10;
ring_len      = 16;

hole_d = 4.5;
hole_x = 15;

difference() {
    union() {
        // Grundplatte: x in [-20,20], y in [-15,15], z in [0,4]
        translate([-plate_x/2, -plate_y/2, 0])
            cube([plate_x, plate_y, plate_z]);

        // Klemmring, Achse parallel Y durch (x=0, z=18)
        translate([0, 0, ring_center_z])
            rotate([90, 0, 0])
                cylinder(h = ring_len, r = ring_outer_r, center = true);
    }

    // Ringbohrung (r=10), beidseitig verlängert
    translate([0, 0, ring_center_z])
        rotate([90, 0, 0])
            cylinder(h = ring_len + 2, r = ring_inner_r, center = true);

    // Montagebohrungen entlang Z, durch gesamte Platte
    translate([ hole_x, 0, -1])
        cylinder(h = plate_z + 2, d = hole_d);
    translate([-hole_x, 0, -1])
        cylinder(h = plate_z + 2, d = hole_d);
}
