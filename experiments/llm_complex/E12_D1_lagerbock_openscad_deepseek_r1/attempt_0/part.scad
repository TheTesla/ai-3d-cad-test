$fn = 128;

// Parametrische Maße in mm
plate_x = 80;
plate_y = 40;
plate_z = 8;

block_x = 30;
block_y = 36;
block_z = 32;
block_z0 = plate_z;

bore_r = 10;
bore_z = 26;
bore_len = 38;

rib_x = 12;
rib_y = 8;
rib_z = 18;
rib_z0 = plate_z;
rib_y_offset = 4; // y von -4 bis 4
rib_inner_x = block_x / 2; // 15

mount_d = 7;
mount_x = 28;
mount_y = 0;

// Grundkörper
union() {
    // Grundplatte: x [-40,40], y [-20,20], z [0,8]
    translate([-plate_x / 2, -plate_y / 2, 0])
        cube([plate_x, plate_y, plate_z]);

    // Lagerblock: x [-15,15], y [-18,18], z [8,40]
    translate([-block_x / 2, -block_y / 2, block_z0])
        cube([block_x, block_y, block_z]);

    // Rechte Verstärkungsrippe: x [15,27], y [-4,4], z [8,26]
    translate([rib_inner_x, -rib_y_offset, rib_z0])
        cube([rib_x, rib_y, rib_z]);

    // Linke Verstärkungsrippe: x [-27,-15], y [-4,4], z [8,26]
    translate([-rib_inner_x - rib_x, -rib_y_offset, rib_z0])
        cube([rib_x, rib_y, rib_z]);
}

// Abzüge
difference() {
    union() {
        translate([-plate_x / 2, -plate_y / 2, 0])
            cube([plate_x, plate_y, plate_z]);
        translate([-block_x / 2, -block_y / 2, block_z0])
            cube([block_x, block_y, block_z]);
        translate([rib_inner_x, -rib_y_offset, rib_z0])
            cube([rib_x, rib_y, rib_z]);
        translate([-rib_inner_x - rib_x, -rib_y_offset, rib_z0])
            cube([rib_x, rib_y, rib_z]);
    }

    // Querbohrung entlang Y, Achse durch x=0, z=26
    translate([0, 0, bore_z])
        rotate([90, 0, 0])
            cylinder(h = bore_len, r = bore_r, center = true);

    // Montagebohrung rechts
    translate([mount_x, mount_y, -1])
        cylinder(h = plate_z + 2, d = mount_d);

    // Montagebohrung links
    translate([-mount_x, mount_y, -1])
        cylinder(h = plate_z + 2, d = mount_d);
}
