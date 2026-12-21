from build123d import *
p = Pos(0,-12.5,-8) * Box(300, 25, 8, align=(Align.MIN, Align.MIN, Align.MIN))
for k in range(12):
    p -= Pos(50+20*k, 0, -9) * Cylinder(3.5, 10, align=(Align.CENTER, Align.CENTER, Align.MIN))
export_stl(p, "out.stl")
