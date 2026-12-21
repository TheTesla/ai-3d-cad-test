$fn = 64;

// Parameters (mm)
plate_x = 80;
plate_y = 40;
plate_z = 8;
block_x = 30;
block_y = 36;
block_z = 32;
bore_r = 10;
bore_z = 26;
rib_x = 12;
rib_y = 8;
rib_z = 18;
mount_d = 7;
mount_x = 28;
mount_y = 0;

// Base plate: x [-40,40], y [-20,20], z [0,8]
module base_plate() {
    translate([-plate_x/2, -plate_y/2, 0])
        cube([plate_x, plate_y, plate_z]);
}

// Bearing block: x [-15,15], y [-18,18], z [8,40]
module bearing_block() {
    translate([-block_x/2, -block_y/2, plate_z])
        cube([block_x, block_y, block_z]);
}

// Cross bore along Y, r=10, axis at x=0, z=26, through block (y -19..19)
module cross_bore() {
    translate([0, -19, bore_z])
        rotate([-90, 0, 0])
            cylinder(h = 38, r = bore_r);
}

// Reinforcement ribs: 12 x 8 x 18, right x [15,27], left x [-27,-15], y [-4,4], z [8,26]
module ribs() {
    translate([15, -4, plate_z])
        cube([rib_x, rib_y, rib_z]);
    translate([-27, -4, plate_z])
        cube([rib_x, rib_y, rib_z]);
}

// Mounting holes along Z, d=7, at (±28, 0), through plate z 0..8
module mount_holes() {
    translate([mount_x, mount_y, -1])
        cylinder(h = plate_z + 2, d = mount_d);
    translate([-mount_x, mount_y, -1])
        cylinder(h = plate_z + 2, d = mount_d);
}

union() {
    difference() {
        union() {
            base_plate();
            bearing_block();
            ribs();
        }
        cross_bore();
        mount_holes();
    }
}
