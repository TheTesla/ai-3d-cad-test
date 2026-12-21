import FreeCAD as App, Part
p = Part.makeBox(26, 90, 69.8, App.Vector(0, -45, 0))
for sy in (1, -1):
    p = p.cut(Part.makeCylinder(7.15, 28, App.Vector(-1, sy * 32, 7.8), App.Vector(1, 0, 0)))
p = p.cut(Part.makeCylinder(8.5, 28, App.Vector(-1, 0, 32.8), App.Vector(1, 0, 0)))
for sy in (1, -1):
    p = p.cut(Part.makeCylinder(3.3, 14.5, App.Vector(-1, sy * 30, 39.8), App.Vector(1, 0, 0)))
p = p.removeSplitter()
p.exportStl("out.stl")
