// Wandhalterung fuer eine Stange (Rohrhalter)
// Einheiten: mm, Z nach oben. Ursprung: Plattenmitte auf Unterseite.

// --- Parameter ---
$fn = 96;

// Grundplatte
plate_x = 40;
plate_y = 30;
plate_z = 4;

// Klemmring (Hohlzylinder, Achse parallel Y)
ring_outer_r = 15;
ring_inner_r = 10;
ring_len     = 16;   // Laenge entlang Y, zentriert bei y = 0
ring_axis_z  = 18;   // Achshoehe -> tiefster Punkt z = 3 (1 mm in Platte)

// Montagebohrungen (entlang Z)
mount_hole_d = 4.5;
mount_hole_x = 15;
mount_hole_y = 0;
hole_cut_extra = 2;  // Ueberstand fuer sauberen Durchgang

// --- Koerper ---
difference() {
    // Platte + Aussenring vereinigen
    union() {
        // Grundplatte: x in [-20,20], y in [-15,15], z in [0,4]
        translate([-plate_x / 2, -plate_y / 2, 0])
            cube([plate_x, plate_y, plate_z]);

        // Aussenring: Zylinder entlang Y, zentriert bei y=0
        translate([0, 0, ring_axis_z])
            rotate([90, 0, 0])
                cylinder(h = ring_len, r = ring_outer_r, center = true);
    }

    // Ringbohrung (r = 10), gleiche Achse, bleibt frei
    translate([0, 0, ring_axis_z])
        rotate([90, 0, 0])
            cylinder(h = ring_len + hole_cut_extra, r = ring_inner_r, center = true);

    // Montagebohrung 1: (x = +15, y = 0) durch gesamte Platte
    translate([mount_hole_x, mount_hole_y, -hole_cut_extra / 2])
        cylinder(h = plate_z + hole_cut_extra, d = mount_hole_d);

    // Montagebohrung 2: (x = -15, y = 0) durch gesamte Platte
    translate([-mount_hole_x, mount_hole_y, -hole_cut_extra / 2])
        cylinder(h = plate_z + hole_cut_extra, d = mount_hole_d);
}
