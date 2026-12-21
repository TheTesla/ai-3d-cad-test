import cadquery as cq
p = cq.Solid.makeBox(26, 90, 69.8, cq.Vector(0, -45, 0))
for sy in (1, -1):
    p = p.cut(cq.Solid.makeCylinder(7.15, 28, cq.Vector(-1, sy * 32, 7.8), cq.Vector(1, 0, 0)))
p = p.cut(cq.Solid.makeCylinder(8.5, 28, cq.Vector(-1, 0, 32.8), cq.Vector(1, 0, 0)))
for sy in (1, -1):
    p = p.cut(cq.Solid.makeCylinder(3.3, 14.5, cq.Vector(-1, sy * 30, 39.8), cq.Vector(1, 0, 0)))
p = p.clean()
cq.exporters.export(p, "out.stl")
