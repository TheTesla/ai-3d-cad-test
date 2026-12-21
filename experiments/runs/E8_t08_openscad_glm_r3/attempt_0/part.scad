$fn = 64;

// ---- Parameters (mm) ----
plate_lx = 40;          // plate X size
plate_ly = 30;          // plate Y size
plate_lz = 4;           // plate Z size
plate_x0 = -20;         // plate x range [-20,20]
plate_y0 = -15;         // plate y range [-15,15]

ring_or = 15;           // ring outer radius
ring_ir = 10;           // ring inner radius (bore stays free)
ring_len = 16;          // ring length along Y, centered at y=0
ring_cx = 0;            // ring axis x position
ring_cz = 18;           // ring axis z position
ring_overlap = 1;       // ring dips into plate by 1 mm (lowest point z=3)

hole_d = 4.5;           // mounting hole diameter
hole_x = 15;            // hole x positions (+/-)
hole_y = 0;             // hole y position

// ---- Plate: x in [-20,20], y in [-15,15], z in [0,4] ----
module plate() {
    translate([plate_x0, plate_y0, 0])
        cube([plate_lx, plate_ly, plate_lz]);
}

// ---- Klemmring: hollow cylinder, axis parallel to Y through (x=0, z=18) ----
// Outer cylinder spans y in [-8,8]; lowest point z = 18-15 = 3 (1 mm into plate).
module ring_outer() {
    translate([ring_cx, -ring_len/2, ring_cz])
        rotate([-90, 0, 0])
            cylinder(h = ring_len, r = ring_or, center = false);
}

module ring_bore() {
    // bore must cut fully through the ring along Y (extend beyond both faces)
    translate([ring_cx, -ring_len/2 - 1, ring_cz])
        rotate([-90, 0, 0])
            cylinder(h = ring_len + 2, r = ring_ir, center = false);
}

// ---- Mounting through-holes along Z through entire plate ----
module mounting_holes() {
    for (sx = [1, -1]) {
        translate([sx * hole_x, hole_y, -1])
            cylinder(h = plate_lz + 2, d = hole_d, center = false);
    }
}

// ---- Assembly ----
difference() {
    union() {
        plate();
        ring_outer();
    }
    ring_bore();
    mounting_holes();
}
