import cadquery as cq
p = cq.Solid.makeBox(6, 84, 40, cq.Vector(-6, -42, 0))
for z0 in (27.0, 34.0):
    pts = [cq.Vector(-6, -42, z0 - 1.5), cq.Vector(-6, -42, z0 + 1.5), cq.Vector(-4.8, -42, z0)]
    wire = cq.Wire.makePolygon(pts + [pts[0]])
    p = p.cut(cq.Solid.extrudeLinear(wire, [], cq.Vector(0, 84, 0)))
p = p.cut(cq.Solid.makeCylinder(8.5, 9, cq.Vector(-7, 0, 13), cq.Vector(1, 0, 0)))
for sy in (1, -1):
    p = p.cut(cq.Solid.makeCylinder(3.2, 8, cq.Vector(-7, sy * 30, 20), cq.Vector(1, 0, 0)))
    p = p.cut(cq.Solid.makeCylinder(5.5, 6, cq.Vector(-7, sy * 30, 20), cq.Vector(1, 0, 0)))
p = p.clean()
cq.exporters.export(p, "out.stl")
