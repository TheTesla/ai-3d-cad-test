$fn = 96;
difference() {
    union() {
        translate([-20, -15, 0]) cube([40, 30, 4]);
        translate([0, -8, 18]) rotate([-90, 0, 0]) cylinder(h = 16, r = 15);
    }
    translate([0, -10, 18]) rotate([-90, 0, 0]) cylinder(h = 20, r = 10);
    translate([15, 0, -1]) cylinder(h = 6, d = 4.5);
    translate([-15, 0, -1]) cylinder(h = 6, d = 4.5);
}
