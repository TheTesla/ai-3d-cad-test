import cadquery as cq
p = cq.Solid.makeCylinder(3.0, 13.5, cq.Vector(0, 0, 0), cq.Vector(1, 0, 0))
p = p.fuse(cq.Solid.makeCylinder(5.3, 4.0, cq.Vector(-4, 0, 0), cq.Vector(1, 0, 0)))
p = p.clean()
cq.exporters.export(p, "out.stl")
