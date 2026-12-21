// Wall bracket for a rod (pipe holder)
// All dimensions in mm. Z up.

// ---------- Parameters ----------
plate_x = 40;            // plate length along X
plate_y = 30;            // plate width along Y
plate_z = 4;             // plate thickness along Z

ring_outer_r = 15;       // clamp ring outer radius
ring_inner_r = 10;       // clamp ring inner radius (bore stays free)
ring_len_y = 16;         // ring length along Y
ring_center_z = 18;      // ring axis: parallel to Y through (x=0, z=18)
ring_y_center = 0;       // ring centered at y=0

hole_d = 4.5;            // mounting through-hole diameter
hole_x = 15;             // mounting holes at x=+-15
hole_y = 0;              // mounting holes at y=0

$fn = 64;

// ---------- Base plate ----------
// x in [-20,20], y in [-15,15], z in [0,4]
module base_plate() {
    translate([0, 0, plate_z / 2])
        cube([plate_x, plate_y, plate_z], center = true);
}

// ---------- Clamp ring (hollow cylinder, axis along Y) ----------
// Axis parallel to Y through (x=0, z=18); z in [3, 33] (penetrates plate by 1 mm)
module clamp_ring() {
    translate([0, ring_y_center, ring_center_z])
        rotate([90, 0, 0])                 // rotate cylinder axis to Y
            difference() {
                cylinder(h = ring_len_y, r = ring_outer_r, center = true);
                cylinder(h = ring_len_y + 2, r = ring_inner_r, center = true);
            }
}

// ---------- Mounting through-holes along Z ----------
module mounting_holes() {
    for (sx = [hole_x, -hole_x]) {
        translate([sx, hole_y, -1])
            cylinder(h = plate_z + 2, d = hole_d);
    }
}

// ---------- Assembly ----------
difference() {
    union() {
        base_plate();
        clamp_ring();   // intersects plate (lowest point z = 3) -> connected
    }
    mounting_holes();
}
