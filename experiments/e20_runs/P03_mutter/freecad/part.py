import FreeCAD as App, Part
p = Part.makeCylinder(15.0, 16.0, App.Vector(0, 0, 0), App.Vector(1, 0, 0))
p = p.cut(Part.makeCylinder(8.1, 18.0, App.Vector(-1, 0, 0), App.Vector(1, 0, 0)))
p = p.removeSplitter()
p.exportStl("out.stl")
