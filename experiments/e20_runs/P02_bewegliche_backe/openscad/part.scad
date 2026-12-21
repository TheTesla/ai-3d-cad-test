$fn = 64;
difference() {
  translate([0,-45,0]) cube([26,90,69.8]);
  for (sy=[-32,32]) translate([-1,sy,7.8]) rotate([0,90,0]) cylinder(h=28, r=7.15);
  translate([-1,0,32.8]) rotate([0,90,0]) cylinder(h=28, r=8.5);
  for (sy=[-30,30]) translate([-1,sy,39.8]) rotate([0,90,0]) cylinder(h=14.5, r=3.3);
}
