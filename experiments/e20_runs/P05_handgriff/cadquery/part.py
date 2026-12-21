import cadquery as cq
p = cq.Solid.makeCylinder(5.0, 150.0, cq.Vector(0, -75, 0), cq.Vector(0, 1, 0))
for y0 in (66.0, -75.0):
    p = p.fuse(cq.Solid.makeCylinder(7.5, 9.0, cq.Vector(0, y0, 0), cq.Vector(0, 1, 0)))
p = p.clean()
cq.exporters.export(p, "out.stl")
