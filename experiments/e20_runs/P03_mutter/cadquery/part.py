import cadquery as cq
p = cq.Solid.makeCylinder(15.0, 16.0, cq.Vector(0, 0, 0), cq.Vector(1, 0, 0))
p = p.cut(cq.Solid.makeCylinder(8.1, 18.0, cq.Vector(-1, 0, 0), cq.Vector(1, 0, 0)))
p = p.clean()
cq.exporters.export(p, "out.stl")
