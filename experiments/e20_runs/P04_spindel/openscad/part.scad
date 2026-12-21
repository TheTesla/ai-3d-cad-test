$fn = 64;
difference() {
  union() {
    translate([-94,0,0]) rotate([0,90,0]) cylinder(h=139, r=8);
    translate([26.4,0,0]) rotate([0,90,0]) cylinder(h=8, r=12.8);
  }
  translate([40,-10,0]) rotate([-90,0,0]) cylinder(h=20, r=5.25);
}
