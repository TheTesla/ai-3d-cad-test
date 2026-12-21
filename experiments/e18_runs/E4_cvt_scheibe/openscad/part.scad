$fn = 96;
difference() {
  union() {
    translate([0,-12,0]) rotate([-90,0,0]) cylinder(h=10, r=60);
    translate([0,-22,0]) rotate([-90,0,0]) cylinder(h=10, r=22);
    translate([0,-2,0]) rotate([-90,0,0]) cylinder(h=6.16, r1=60, r2=32);
  }
  translate([0,-23,0]) rotate([-90,0,0]) cylinder(h=30, r=8.2);
}
