$fn = 64;

// Parameters
plate_x = 40;
plate_y = 30;
plate_z = 4;
ring_outer_r = 15;
ring_inner_r = 10;
ring_len = 16;
ring_center_z = 18;
hole_d = 4.5;
hole_x = 15;

// Ring: axis along Y, center at (x=0, z=18), y in [-8, 8]
// Cylinder default axis is Z; rotate 90 deg about X to align with Y.
// Lowest point of ring: z = 18 - 15 = 3 (1 mm overlap into plate).
module ring() {
    translate([0, 0, ring_center_z])
        rotate([90, 0, 0])
            difference() {
                cylinder(h = ring_len, r = ring_outer_r, center = true);
                cylinder(h = ring_len + 2, r = ring_inner_r, center = true);
            }
}

// Base plate: x in [-20,20], y in [-15,15], z in [0,4]
module plate() {
    translate([-plate_x/2, -plate_y/2, 0])
        cube([plate_x, plate_y, plate_z]);
}

// Mounting holes: through plate along Z, d=4.5 at (±15, 0)
module holes() {
    for (sx = [1, -1])
        translate([sx * hole_x, 0, -1])
            cylinder(h = plate_z + 2, d = hole_d);
}

difference() {
    union() {
        plate();
        ring();
    }
    holes();
}
