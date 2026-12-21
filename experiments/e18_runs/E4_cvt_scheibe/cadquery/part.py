import cadquery as cq
p = cq.Solid.makeCylinder(60.0, 10.0, cq.Vector(0, -12, 0), cq.Vector(0, 1, 0))
p = p.fuse(cq.Solid.makeCylinder(22.0, 10.0, cq.Vector(0, -22, 0), cq.Vector(0, 1, 0)))
p = p.fuse(cq.Solid.makeCone(60.0, 32.0, 6.16, cq.Vector(0, -2, 0), cq.Vector(0, 1, 0)))
p = p.cut(cq.Solid.makeCylinder(8.2, 30.0, cq.Vector(0, -23, 0), cq.Vector(0, 1, 0)))
p = p.clean()
cq.exporters.export(p, "out.stl")
