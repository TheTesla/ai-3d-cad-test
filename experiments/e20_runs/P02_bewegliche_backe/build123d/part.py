from build123d import *
A = (Align.CENTER, Align.CENTER, Align.MIN)
p = Pos(0,-45,0) * Box(26, 90, 69.8, align=(Align.MIN, Align.MIN, Align.MIN))
for sy in (1, -1):
    p -= Pos(-1, sy*32, 7.8) * Rot(0,90,0) * Cylinder(7.15, 28, align=A)
p -= Pos(-1, 0, 32.8) * Rot(0,90,0) * Cylinder(8.5, 28, align=A)
for sy in (1, -1):
    p -= Pos(-1, sy*30, 39.8) * Rot(0,90,0) * Cylinder(3.3, 14.5, align=A)
export_stl(p, "out.stl")
