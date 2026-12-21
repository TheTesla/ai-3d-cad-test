from build123d import *
p = Rot(0,90,0) * Cylinder(7, 140, align=(Align.CENTER, Align.CENTER, Align.MIN))
export_stl(p, "out.stl")
