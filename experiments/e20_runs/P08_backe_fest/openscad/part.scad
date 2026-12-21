$fn = 64;
difference() {
  translate([-6,-42,0]) cube([6,84,40]);
  translate([-7,0,13]) rotate([0,90,0]) cylinder(h=9, r=8.5);
  for (sy=[-30,30]) translate([-7,sy,20]) rotate([0,90,0]) cylinder(h=8, r=3.2);
  for (sy=[-30,30]) translate([-7,sy,20]) rotate([0,90,0]) cylinder(h=6, r=5.5);
  translate([0,42,0]) rotate([90,0,0]) linear_extrude(84) polygon([[-6,25.5],[-6,28.5],[-4.8,27]]);
  translate([0,42,0]) rotate([90,0,0]) linear_extrude(84) polygon([[-6,32.5],[-6,35.5],[-4.8,34]]);
}
