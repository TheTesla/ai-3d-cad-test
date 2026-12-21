import FreeCAD as App, Part
p = Part.makeCylinder(7.0, 140.0, App.Vector(0, 0, 0), App.Vector(1, 0, 0))
p = p.removeSplitter()
p.exportStl("out.stl")
