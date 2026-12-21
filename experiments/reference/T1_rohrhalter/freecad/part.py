import FreeCAD as App
import Part

plate = Part.makeBox(40, 30, 4, App.Vector(-20, -15, 0))
ring = Part.makeCylinder(15, 16, App.Vector(0, -8, 18), App.Vector(0, 1, 0))
ring_hole = Part.makeCylinder(10, 20, App.Vector(0, -10, 18), App.Vector(0, 1, 0))
shape = plate.fuse(ring).cut(ring_hole)
for x in (-15, 15):
    hole = Part.makeCylinder(2.25, 6, App.Vector(x, 0, -1), App.Vector(0, 0, 1))
    shape = shape.cut(hole)
shape.exportStl("out.stl")
