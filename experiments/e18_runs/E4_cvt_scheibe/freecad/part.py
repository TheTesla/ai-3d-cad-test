import FreeCAD as App, Part
p = Part.makeCylinder(60.0, 10.0, App.Vector(0, -12, 0), App.Vector(0, 1, 0))
p = p.fuse(Part.makeCylinder(22.0, 10.0, App.Vector(0, -22, 0), App.Vector(0, 1, 0)))
p = p.fuse(Part.makeCone(60.0, 32.0, 6.16, App.Vector(0, -2, 0), App.Vector(0, 1, 0)))
p = p.cut(Part.makeCylinder(8.2, 30.0, App.Vector(0, -23, 0), App.Vector(0, 1, 0)))
p = p.removeSplitter()
p.exportStl("out.stl")
