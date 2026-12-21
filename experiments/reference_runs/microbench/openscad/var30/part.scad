$fn = 64;
L = 30;
difference() {
    cube([L, 10, 5]);
    translate([L/2, 5, -1]) cylinder(h = 7, d = 3);
}
