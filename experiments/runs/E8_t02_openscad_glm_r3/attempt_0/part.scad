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
hole_y = 0;

// Ring axis parallel to Y, through (x=0, z=18), y in [-8, 8]
// Lowest point of ring: z = 18 - 15 = 3 (1 mm into plate)

difference() {
    union() {
        // Base plate: x in [-20,20], y in [-15,15], z in [0,4]
        translate([-plate_x/2, -plate_y/2, 0])
            cube([plate_x, plate_y, plate_z]);

        // Clamp ring: hollow cylinder, axis along Y
        translate([0, -ring_len/2, ring_center_z])
            rotate([-90, 0, 0])
                cylinder(h = ring_len, r = ring_outer_r, center = false);
    }

    // Ring bore (r=10), full length plus margin
    translate([0, -ring_len/2 - 1, ring_center_z])
        rotate([-90, 0, 0])
            cylinder(h = ring_len + 2, r = ring_inner_r, center = false);

    // Mounting holes d=4.5 through plate along Z
    translate([hole_x, hole_y, -1])
        cylinder(h = plate_z + 2, d = hole_d, center = false);
    translate([-hole_x, hole_y, -1])
        cylinder(h = plate_z + 2, d = hole_d, center = false);
}
