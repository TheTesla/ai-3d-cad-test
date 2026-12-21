from build123d import *
A = (Align.CENTER, Align.CENTER, Align.MIN)
p = Pos(-6,-42,0) * Box(6, 84, 40, align=(Align.MIN, Align.MIN, Align.MIN))
for z0 in (27.0, 34.0):
    w = Wire.make_polygon([Vector(-6,-42,z0-1.5), Vector(-6,-42,z0+1.5), Vector(-4.8,-42,z0)], close=True)
    p -= extrude(Face(w), amount=84)
p -= Pos(-7, 0, 13) * Rot(0,90,0) * Cylinder(8.5, 9, align=A)
for sy in (1, -1):
    p -= Pos(-7, sy*30, 20) * Rot(0,90,0) * Cylinder(3.2, 8, align=A)
    p -= Pos(-7, sy*30, 20) * Rot(0,90,0) * Cylinder(5.5, 6, align=A)
export_stl(p, "out.stl")
