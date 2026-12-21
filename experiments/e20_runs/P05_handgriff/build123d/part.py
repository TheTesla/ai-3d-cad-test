from build123d import *
A = (Align.CENTER, Align.CENTER, Align.MIN)
p = Pos(0,-75,0) * Rot(-90,0,0) * Cylinder(5, 150, align=A)
p += Pos(0,66,0) * Rot(-90,0,0) * Cylinder(7.5, 9, align=A)
p += Pos(0,-75,0) * Rot(-90,0,0) * Cylinder(7.5, 9, align=A)
export_stl(p, "out.stl")
