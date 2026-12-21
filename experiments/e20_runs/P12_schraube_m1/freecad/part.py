import FreeCAD as App, Part
p = Part.makeCylinder(3.0, 13.5, App.Vector(0, 0, 0), App.Vector(1, 0, 0))
p = p.fuse(Part.makeCylinder(5.3, 4.0, App.Vector(-4, 0, 0), App.Vector(1, 0, 0)))
p = p.removeSplitter()
p.exportStl("out.stl")
