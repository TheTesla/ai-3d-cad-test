$fn = 64;
difference() {
  translate([0,-12.5,-8]) cube([300,25,8]);
  for (k=[0:11]) translate([50+20*k,0,-9]) cylinder(h=10, r=3.5);
}
