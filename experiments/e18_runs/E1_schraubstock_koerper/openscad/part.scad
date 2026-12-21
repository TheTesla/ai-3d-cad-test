$fn = 64;
difference() {
  union() {
    translate([-125,-45,0]) cube([170,90,14]);
    translate([-125,-45,0]) cube([25,90,84]);
    translate([-190,0,47]) rotate([0,90,0]) cylinder(h=65, r=16);
  }
  translate([-126,32,22]) rotate([0,90,0]) cylinder(h=26, r=7);
  translate([-126,-32,22]) rotate([0,90,0]) cylinder(h=26, r=7);
  translate([-126,0,47]) rotate([0,90,0]) cylinder(h=27, r=8.5);
  translate([-121,0,47]) rotate([0,90,0]) cylinder(h=16, r=15.15);
  translate([-189,0,47]) rotate([0,90,0]) cylinder(h=64, r=13.5);
  for (fx=[-80,25]) for (sy=[-32,32]) translate([fx,sy,-1]) cylinder(h=16, r=4.5);
  for (sy=[-30,30]) translate([-114.2,sy,54]) rotate([0,90,0]) cylinder(h=14.5, r=3.3);
}
