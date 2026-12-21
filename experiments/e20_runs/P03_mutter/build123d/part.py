from build123d import *
A = (Align.CENTER, Align.CENTER, Align.MIN)
p = Rot(0,90,0) * Cylinder(15, 16, align=A)
p -= Pos(-1,0,0) * Rot(0,90,0) * Cylinder(8.1, 18, align=A)
export_stl(p, "out.stl")
