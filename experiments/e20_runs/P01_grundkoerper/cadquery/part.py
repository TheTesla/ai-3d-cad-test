import cadquery as cq
p = cq.Solid.makeBox(170, 90, 14, cq.Vector(-125, -45, 0))
p = p.fuse(cq.Solid.makeBox(25, 90, 84, cq.Vector(-125, -45, 0)))
p = p.fuse(cq.Solid.makeCylinder(16.0, 65.0, cq.Vector(-190, 0, 47), cq.Vector(1, 0, 0)))
for sy in (1, -1):
    p = p.cut(cq.Solid.makeCylinder(7.0, 26, cq.Vector(-126, sy * 32, 22), cq.Vector(1, 0, 0)))
p = p.cut(cq.Solid.makeCylinder(8.5, 27, cq.Vector(-126, 0, 47), cq.Vector(1, 0, 0)))
p = p.cut(cq.Solid.makeCylinder(15.15, 16, cq.Vector(-121, 0, 47), cq.Vector(1, 0, 0)))
p = p.cut(cq.Solid.makeCylinder(13.5, 64, cq.Vector(-189, 0, 47), cq.Vector(1, 0, 0)))
for fx in (-80, 25):
    for sy in (1, -1):
        p = p.cut(cq.Solid.makeCylinder(4.5, 16, cq.Vector(fx, sy * 32, -1), cq.Vector(0, 0, 1)))
for sy in (1, -1):
    p = p.cut(cq.Solid.makeCylinder(3.3, 14.5, cq.Vector(-114.2, sy * 30, 54), cq.Vector(1, 0, 0)))
p = p.clean()
cq.exporters.export(p, "out.stl")
