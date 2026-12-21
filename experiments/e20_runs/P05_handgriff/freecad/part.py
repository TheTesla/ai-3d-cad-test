import FreeCAD as App, Part
p = Part.makeCylinder(5.0, 150.0, App.Vector(0, -75, 0), App.Vector(0, 1, 0))
for y0 in (66.0, -75.0):
    p = p.fuse(Part.makeCylinder(7.5, 9.0, App.Vector(0, y0, 0), App.Vector(0, 1, 0)))
p = p.removeSplitter()
p.exportStl("out.stl")
