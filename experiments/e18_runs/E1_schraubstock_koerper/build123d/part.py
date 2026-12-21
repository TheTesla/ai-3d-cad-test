from build123d import *
p = Pos(-125,-45,0) * Box(170, 90, 14, align=(Align.MIN, Align.MIN, Align.MIN))
p += Pos(-125,-45,0) * Box(25, 90, 84, align=(Align.MIN, Align.MIN, Align.MIN))
p += Pos(-190,0,47) * Rot(0,90,0) * Cylinder(16, 65, align=(Align.CENTER, Align.CENTER, Align.MIN))
for sy in (1, -1):
    p -= Pos(-126, sy*32, 22) * Rot(0,90,0) * Cylinder(7, 26, align=(Align.CENTER, Align.CENTER, Align.MIN))
p -= Pos(-126,0,47) * Rot(0,90,0) * Cylinder(8.5, 27, align=(Align.CENTER, Align.CENTER, Align.MIN))
p -= Pos(-121,0,47) * Rot(0,90,0) * Cylinder(15.15, 16, align=(Align.CENTER, Align.CENTER, Align.MIN))
p -= Pos(-189,0,47) * Rot(0,90,0) * Cylinder(13.5, 64, align=(Align.CENTER, Align.CENTER, Align.MIN))
for fx in (-80, 25):
    for sy in (1, -1):
        p -= Pos(fx, sy*32, -1) * Cylinder(4.5, 16, align=(Align.CENTER, Align.CENTER, Align.MIN))
for sy in (1, -1):
    p -= Pos(-114.2, sy*30, 54) * Rot(0,90,0) * Cylinder(3.3, 14.5, align=(Align.CENTER, Align.CENTER, Align.MIN))
export_stl(p, "out.stl")
