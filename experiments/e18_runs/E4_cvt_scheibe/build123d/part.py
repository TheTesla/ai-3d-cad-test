from build123d import *
R = Rot(-90, 0, 0)
p = Pos(0,-12,0) * R * Cylinder(60, 10, align=(Align.CENTER, Align.CENTER, Align.MIN))
p += Pos(0,-22,0) * R * Cylinder(22, 10, align=(Align.CENTER, Align.CENTER, Align.MIN))
p += Pos(0,-2,0) * R * Cone(60, 32, 6.16, align=(Align.CENTER, Align.CENTER, Align.MIN))
p -= Pos(0,-23,0) * R * Cylinder(8.2, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))
export_stl(p, "out.stl")
