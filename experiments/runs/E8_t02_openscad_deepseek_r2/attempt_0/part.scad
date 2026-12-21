$fn = 64;

// Parameter (mm)
plate_x = 40;
plate_y = 30;
plate_z = 4;

ring_outer_r = 15;
ring_inner_r = 10;
ring_length  = 16;
ring_center_z = 18;   // Achse parallel Y durch (x=0, z=18)

mount_hole_d = 4.5;
mount_hole_x = 15;
mount_hole_y = 0;

difference() {
    union() {
        // Grundplatte: x [-20,20], y [-15,15], z [0,4]
        translate([-plate_x/2, -plate_y/2, 0])
            cube([plate_x, plate_y, plate_z]);

        // Klemmring: Achse parallel Y, zentriert bei y=0
        // Rotate([90,0,0]) dreht die Zylinderachse auf die Y-Achse.
        translate([0, 0, ring_center_z])
            rotate([90, 0, 0])
                cylinder(h = ring_length, r = ring_outer_r, center = true);
    }

    // Ringbohrung, bleibt frei
    translate([0, 0, ring_center_z])
        rotate([90, 0, 0])
            cylinder(h = ring_length + 2, r = ring_inner_r, center = true);

    // Montagebohrungen entlang Z durch die gesamte Platte
    translate([ mount_hole_x, mount_hole_y, -1])
        cylinder(h = plate_z + 2, d = mount_hole_d);
    translate([-mount_hole_x, mount_hole_y, -1])
        cylinder(h = plate_z + 2, d = mount_hole_d);
}
