import cadquery as cq
p = cq.Solid.makeCylinder(8.0, 139.0, cq.Vector(-94, 0, 0), cq.Vector(1, 0, 0))
p = p.fuse(cq.Solid.makeCylinder(12.8, 8.0, cq.Vector(26.4, 0, 0), cq.Vector(1, 0, 0)))
p = p.cut(cq.Solid.makeCylinder(5.25, 20.0, cq.Vector(40, -10, 0), cq.Vector(0, 1, 0)))
p = p.clean()
cq.exporters.export(p, "out.stl")
