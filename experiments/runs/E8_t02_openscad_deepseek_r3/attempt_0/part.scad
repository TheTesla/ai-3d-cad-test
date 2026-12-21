// Wandhalterung fuer eine Stange (Rohrhalter)
// Einheiten: mm, Z nach oben

$fn = 96;

// ---- Parameter ----
plate_x = 40;
plate_y = 30;
plate_z = 4;

ring_outer_r = 15;
ring_inner_r = 10;
ring_length  = 16;
ring_center_z = 18;

hole_d  = 4.5;
hole_x  = 15;
hole_y  = 0;

eps = 1; // Ueberstand fuer saubere boolesche Schnitte

// ---- Konstruktion ----
difference() {
    union() {
        // Grundplatte: x in [-20,20], y in [-15,15], z in [0,4]
        translate([-plate_x/2, -plate_y/2, 0])
            cube([plate_x, plate_y, plate_z]);

        // Klemmring: Achse parallel Y durch (x=0, z=18), y in [-8,8]
        translate([0, 0, ring_center_z])
            rotate([90, 0, 0])
                cylinder(h = ring_length, r = ring_outer_r, center = true);
    }

    // Ringbohrung r=10 (bleibt frei, tiefster Punkt z=8 > 4)
    translate([0, 0, ring_center_z])
        rotate([90, 0, 0])
            cylinder(h = ring_length + 2*eps, r = ring_inner_r, center = true);

    // Montagebohrungen d=4.5 entlang Z
    translate([ hole_x, hole_y, -eps])
        cylinder(h = plate_z + 2*eps, d = hole_d);
    translate([-hole_x, hole_y, -eps])
        cylinder(h = plate_z + 2*eps, d = hole_d);
}
