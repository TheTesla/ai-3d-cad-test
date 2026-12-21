from build123d import *
A = (Align.CENTER, Align.CENTER, Align.MIN)
p = Pos(-94,0,0) * Rot(0,90,0) * Cylinder(8, 139, align=A)
p += Pos(26.4,0,0) * Rot(0,90,0) * Cylinder(12.8, 8, align=A)
p -= Pos(40,-10,0) * Rot(-90,0,0) * Cylinder(5.25, 20, align=A)
export_stl(p, "out.stl")
