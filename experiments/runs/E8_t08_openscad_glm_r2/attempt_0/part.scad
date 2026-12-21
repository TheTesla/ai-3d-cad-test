// Parametrischer Rohrhalter (Wandhalterung fuer eine Stange)
// Alle Masse in mm, Z nach oben

// ---------- Parameter ----------
$fn = 64;

// Grundplatte
plate_x = 40;          // Laenge in X
plate_y = 30;          // Breite in Y
plate_z = 4;           // Hoehe in Z
plate_x_min = -20;     // x in [-20, 20]
plate_y_min = -15;     // y in [-15, 15]

// Klemmring (Hohlzylinder, Achse parallel Y durch (x=0, z=18))
ring_axis_x = 0;
ring_axis_z = 18;
ring_outer_r = 15;     // Aussenradius
ring_inner_r = 10;     // Innenradius (Bohrung bleibt frei)
ring_len = 16;         // Laenge entlang Y, zentriert bei y=0 (y in [-8, 8])
ring_overlap = 1;      // Eintauchen in die Platte: tiefster Punkt z = 3

// Montagebohrungen
hole_d = 4.5;          // Durchmesser
hole_x1 = 15;
hole_x2 = -15;
hole_y = 0;

// ---------- Konstruktion ----------
difference() {
    union() {
        // Grundplatte: x in [-20,20], y in [-15,15], z in [0,4]
        translate([plate_x_min, plate_y_min, 0])
            cube([plate_x, plate_y, plate_z]);

        // Klemmring: Hohlzylinder, Achse parallel Y durch (x=0, z=18)
        // Zylinder in OpenSCAD entlang Z; um 90 Grad um X kippen => Achse entlang Y.
        // Nach rotate([90,0,0]) verlaeuft die Zylinderachse entlang Y.
        // Zentrieren entlang Y (center=true) => y in [-8, 8].
        translate([ring_axis_x, 0, ring_axis_z])
            rotate([90, 0, 0])
                difference() {
                    cylinder(h = ring_len, r = ring_outer_r, center = true);
                    cylinder(h = ring_len + 2, r = ring_inner_r, center = true);
                }
    }

    // Montagebohrungen: Durchgangslocher entlang Z durch die gesamte Platte
    // (Verlaengerung ueber die Platte hinaus fuer sauberen Durchgang)
    translate([hole_x1, hole_y, -1])
        cylinder(h = plate_z + 2, d = hole_d);
    translate([hole_x2, hole_y, -1])
        cylinder(h = plate_z + 2, d = hole_d);
}
