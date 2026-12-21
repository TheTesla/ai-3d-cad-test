import FreeCAD as App
import Part
p = Part.makeBox(170, 90, 14, App.Vector(-125, -45, 0))
p = p.fuse(Part.makeBox(25, 90, 84, App.Vector(-125, -45, 0)))
p = p.fuse(Part.makeCylinder(16.0, 65.0, App.Vector(-190, 0, 47), App.Vector(1, 0, 0)))
for sy in (1, -1):
    p = p.cut(Part.makeCylinder(7.0, 26, App.Vector(-126, sy * 32, 22), App.Vector(1, 0, 0)))
p = p.cut(Part.makeCylinder(8.5, 27, App.Vector(-126, 0, 47), App.Vector(1, 0, 0)))
p = p.cut(Part.makeCylinder(15.15, 16, App.Vector(-121, 0, 47), App.Vector(1, 0, 0)))
p = p.cut(Part.makeCylinder(13.5, 64, App.Vector(-189, 0, 47), App.Vector(1, 0, 0)))
for fx in (-80, 25):
    for sy in (1, -1):
        p = p.cut(Part.makeCylinder(4.5, 16, App.Vector(fx, sy * 32, -1), App.Vector(0, 0, 1)))
for sy in (1, -1):
    p = p.cut(Part.makeCylinder(3.3, 14.5, App.Vector(-114.2, sy * 30, 54), App.Vector(1, 0, 0)))
p = p.removeSplitter()
p.exportStl("out.stl")
