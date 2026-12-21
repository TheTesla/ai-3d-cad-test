from build123d import *
A = (Align.CENTER, Align.CENTER, Align.MIN)
p = Rot(0,90,0) * Cylinder(3, 13.5, align=A)
p += Pos(-4,0,0) * Rot(0,90,0) * Cylinder(5.3, 4, align=A)
export_stl(p, "out.stl")
