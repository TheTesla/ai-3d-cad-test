import FreeCAD as App
import Part
L = 20
shape = Part.makeBox(L, 10, 5).cut(Part.makeCylinder(1.5, 5, App.Vector(L/2, 5, 0), App.Vector(0, 0, 1)))
shape.exportStl("out.stl")
