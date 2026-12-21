import FreeCAD as App, Part
p = Part.makeCylinder(8.0, 139.0, App.Vector(-94, 0, 0), App.Vector(1, 0, 0))
p = p.fuse(Part.makeCylinder(12.8, 8.0, App.Vector(26.4, 0, 0), App.Vector(1, 0, 0)))
p = p.cut(Part.makeCylinder(5.25, 20.0, App.Vector(40, -10, 0), App.Vector(0, 1, 0)))
p = p.removeSplitter()
p.exportStl("out.stl")
