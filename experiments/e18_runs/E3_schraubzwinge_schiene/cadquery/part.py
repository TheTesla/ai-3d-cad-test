import cadquery as cq
p = cq.Solid.makeBox(300, 25, 8, cq.Vector(0, -12.5, -8))
for k in range(12):
    p = p.cut(cq.Solid.makeCylinder(3.5, 10, cq.Vector(50 + 20 * k, 0, -9), cq.Vector(0, 0, 1)))
p = p.clean()
cq.exporters.export(p, "out.stl")
