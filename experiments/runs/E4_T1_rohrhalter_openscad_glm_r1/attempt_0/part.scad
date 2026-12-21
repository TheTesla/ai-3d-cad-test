// Rohrhalter (T1_rohrhalter) — parametrisch, mm
$fn = 64;

// Parameter
plate_l   = 40;   // Platte X
plate_w   = 30;   // Platte Y
plate_h   = 4;    // Platte Z
ring_R    = 15;   // Ring Außenradius
ring_r    = 10;   // Ring Innenradius (Bohrung)
ring_len  = 16;   // Ringlänge entlang Y
ring_cz   = 18;   // Ringachsen-Z
hole_d    = 4.5;  // Montagebohrung Ø
hole_x    = 15;   // Bohrposition X (±)

// Platte: x[-20,20], y[-15,15], z[0,4]
module plate() {
    translate([0, 0, plate_h/2])
        cube([plate_l, plate_w, plate_h], center = true);
}

// Klemmring: Hohlzylinder, Achse parallel Y durch (x=0, z=18), y[-8,8]
module ring() {
    translate([0, 0, ring_cz])
        rotate([90, 0, 0])
            difference() {
                cylinder(h = ring_len, r = ring_R, center = true);
                cylinder(h = ring_len + 2, r = ring_r, center = true);
            }
}

// Montagebohrungen Ø4.5 entlang Z bei (±15, 0), verlängert für saubere Durchgänge
module holes() {
    for (sx = [-1, 1])
        translate([sx * hole_x, 0, -1])
            cylinder(h = plate_h + 2, d = hole_d);
}

// Finaler Körper: Platte ∪ Ring, dann Bohrungen abziehen
difference() {
    union() {
        plate();
        ring();
    }
    holes();
}
