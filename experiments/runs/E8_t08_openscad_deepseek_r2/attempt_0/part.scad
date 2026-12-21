// Wandhalterung fuer eine Stange (Rohrhalter) - parametrisch
// Einheiten: mm, Z nach oben, Ursprung wie spezifiziert

$fn = 64;

// --- Parameter ---
plate_x       = 40;
plate_y       = 30;
plate_z       = 4;
plate_x_min   = -plate_x / 2;   // -20
plate_y_min   = -plate_y / 2;   // -15

ring_center_z = 18;
ring_outer_r  = 15;
ring_inner_r  = 10;
ring_len      = 16;             // y in [-8, 8]

mount_hole_d  = 4.5;
mount_hole_x  = 15;
mount_hole_y  = 0;

eps = 1;                        // Ueberstand fuer saubere Boolesche Schnitte

// --- Koerper ---
difference() {
    union() {
        // Grundplatte: x in [-20,20], y in [-15,15], z in [0,4]
        translate([plate_x_min, plate_y_min, 0])
            cube([plate_x, plate_y, plate_z]);

        // Klemmring: Achse parallel Y durch (x=0, z=18), y in [-8,8]
        // tiefster Punkt z = 18 - 15 = 3 -> 1 mm Ueberlappung mit Platte
        translate([0, 0, ring_center_z])
            rotate([90, 0, 0])
                cylinder(h = ring_len, r = ring_outer_r, center = true);
    }

    // Ringbohrung (frei, r=10), durchgehend entlang Y
    translate([0, 0, ring_center_z])
        rotate([90, 0, 0])
            cylinder(h = ring_len + 2 * eps, r = ring_inner_r, center = true);

    // Montagebohrungen entlang Z, d=4.5, durch gesamte Platte
    translate([mount_hole_x, mount_hole_y, -eps])
        cylinder(h = plate_z + 2 * eps, d = mount_hole_d);
    translate([-mount_hole_x, mount_hole_y, -eps])
        cylinder(h = plate_z + 2 * eps, d = mount_hole_d);
}
