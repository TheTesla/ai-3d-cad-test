// Rohrhalter (Wandhalterung fuer Stange) - OpenSCAD 2021.01
// Alle Masse in mm, Z nach oben.

$fn = 64;

// --- Parameter ---
// Grundplatte
plate_x       = 40;
plate_y       = 30;
plate_z       = 4;
plate_x_off   = -plate_x / 2;   // x in [-20, 20]
plate_y_off   = -plate_y / 2;   // y in [-15, 15]

// Klemmring (Hohlzylinder, Achse parallel Y)
ring_center_z = 18;             // Achshoehe
ring_outer_r  = 15;
ring_inner_r  = 10;
ring_length   = 16;             // y in [-8, 8]
ring_extra    = 2;              // Ueberstand fuer sauberen Schnitt der Bohrung

// Montagebohrungen
mount_d       = 4.5;
mount_x       = 15;
mount_y       = 0;
hole_margin   = 1;              // Ueberstand oben/unten

// --- Konstruktion ---
difference() {
    union() {
        // Grundplatte
        translate([plate_x_off, plate_y_off, 0])
            cube([plate_x, plate_y, plate_z]);

        // Aussenkoerper des Klemmrings
        translate([0, 0, ring_center_z])
            rotate([90, 0, 0])
                cylinder(h = ring_length, r = ring_outer_r, center = true);
    }

    // Ringbohrung (bleibt frei)
    translate([0, 0, ring_center_z])
        rotate([90, 0, 0])
            cylinder(h = ring_length + 2 * ring_extra, r = ring_inner_r, center = true);

    // Montagebohrungen durch die gesamte Platte
    for (sx = [-1, 1]) {
        translate([sx * mount_x, mount_y, -hole_margin])
            cylinder(h = plate_z + 2 * hole_margin, d = mount_d);
    }
}
