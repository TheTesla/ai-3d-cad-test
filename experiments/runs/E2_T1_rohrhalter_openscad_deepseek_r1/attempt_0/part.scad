// Wandhalterung fuer eine Stange (Rohrhalter) - parametrisch
$fn = 64;

// Grundplatte
plate_x        = 40;
plate_y        = 30;
plate_z        = 4;

// Klemmring
ring_outer_r   = 15;
ring_inner_r   = 10;
ring_length    = 16;
ring_center_x  = 0;
ring_center_z  = 18;

// Montagebohrungen
hole_d         = 4.5;
hole_x         = 15;
hole_y         = 0;

difference() {
    union() {
        // Grundplatte: x in [-20,20], y in [-15,15], z in [0,4]
        translate([-plate_x / 2, -plate_y / 2, 0])
            cube([plate_x, plate_y, plate_z]);

        // Aussenkoerper des Klemmrings, Achse parallel Y, zentriert bei y=0
        translate([ring_center_x, 0, ring_center_z])
            rotate([90, 0, 0])
                cylinder(h = ring_length, r = ring_outer_r, center = true);
    }

    // Ringbohrung, leicht verlaengert fuer sauberen Durchgang
    translate([ring_center_x, 0, ring_center_z])
        rotate([90, 0, 0])
            cylinder(h = ring_length + 2, r = ring_inner_r, center = true);

    // Zwei Montagebohrungen entlang Z durch die gesamte Platte
    for (x = [-hole_x, hole_x]) {
        translate([x, hole_y, -1])
            cylinder(h = plate_z + 2, d = hole_d);
    }
}
