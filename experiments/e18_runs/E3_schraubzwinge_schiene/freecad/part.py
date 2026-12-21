import FreeCAD as App, Part
p = Part.makeBox(300, 25, 8, App.Vector(0, -12.5, -8))
for k in range(12):
    p = p.cut(Part.makeCylinder(3.5, 10, App.Vector(50 + 20 * k, 0, -9), App.Vector(0, 0, 1)))
p = p.removeSplitter()
p.exportStl("out.stl")
