import cadquery as cq
p = cq.Solid.makeCylinder(7.0, 140.0, cq.Vector(0, 0, 0), cq.Vector(1, 0, 0))
p = p.clean()
cq.exporters.export(p, "out.stl")
