$fn = 64;

// --- Parameter (mm) ---
plate_x = 40;
plate_y = 30;
plate_z = 4;

ring_center_z = 18;
ring_outer_r  = 15;
ring_inner_r  = 10;
ring_length   = 16;

hole_d = 4.5;
hole_x = 15;
hole_y = 0;

// --- Grundplatte: x in [-20,20], y in [-15,15], z in [0,4] ---
module base_plate() {
    translate([-plate_x/2, -plate_y/2, 0])
        cube([plate_x, plate_y, plate_z]);
}

// --- Klemmring: Achse parallel Y durch (x=0, z=18) ---
module clamp_ring() {
    translate([0, 0, ring_center_z])
        rotate([90, 0, 0]) {
            difference() {
                cylinder(h = ring_length, r = ring_outer_r, center = true);
                cylinder(h = ring_length + 2, r = ring_inner_r, center = true);
            }
        }
}

// --- Gesamtkörper ---
difference() {
    union() {
        base_plate();
        clamp_ring();
    }

    // Montagebohrungen entlang Z, durch die gesamte Platte
    translate([ hole_x, hole_y, -1])
        cylinder(h = plate_z + 2, d = hole_d);
    translate([-hole_x, hole_y, -1])
        cylinder(h = plate_z + 2, d = hole_d);
}
