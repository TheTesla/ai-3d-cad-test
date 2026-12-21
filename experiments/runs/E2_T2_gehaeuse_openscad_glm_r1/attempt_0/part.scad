$fn = 64;

// ================= Parameter =================
outer_x = 66;
outer_y = 46;
outer_z = 26;
wall = 2.5;
inner_x = outer_x - 2*wall;   // 61
inner_y = outer_y - 2*wall;   // 41
inner_z0 = wall;              // 2.5

dome_d = 8;
dome_h = 18;
dome_z0 = wall;               // 2.5
dome_z1 = dome_z0 + dome_h;   // 20.5
dome_cx = 28;
dome_cy = 18;
pilot_d = 3.2;
pilot_depth = 10;

slot_w = 2;
slot_z0 = 8;
slot_z1 = 18;
slot_xs = [-9, -3, 3, 9];

cable_w = 12;
cable_z0 = wall;              // 2.5
cable_z1 = 8.5;

// ================= Body =================
difference() {
    union() {
        // Outer shell: floor + walls (open top)
        difference() {
            translate([-outer_x/2, -outer_y/2, 0])
                cube([outer_x, outer_y, outer_z]);
            // Cavity: open top, floor and walls remain
            translate([-inner_x/2, -inner_y/2, inner_z0])
                cube([inner_x, inner_y, outer_z - inner_z0 + 1]);
        }

        // Four screw domes at corners
        for (sx = [-1, 1], sy = [-1, 1]) {
            translate([sx*dome_cx, sy*dome_cy, dome_z0])
                cylinder(h = dome_h, d = dome_d);
        }
    }

    // Pilot holes in domes (blind, from top down 10 mm)
    for (sx = [-1, 1], sy = [-1, 1]) {
        translate([sx*dome_cx, sy*dome_cy, dome_z1 - pilot_depth])
            cylinder(h = pilot_depth + 1, d = pilot_d);
    }

    // Ventilation slots in front wall (y in [-23,-20.5]), through along Y
    for (x = slot_xs) {
        translate([x - slot_w/2, -outer_y/2 - 1, slot_z0])
            cube([slot_w, wall + 2, slot_z1 - slot_z0]);
    }

    // Cable cutout in rear wall (y in [20.5,23]), through along Y
    translate([-cable_w/2, outer_y/2 - wall - 1, cable_z0])
        cube([cable_w, wall + 2, cable_z1 - cable_z0]);
}
