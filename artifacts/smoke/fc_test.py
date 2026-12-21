import FreeCAD, Part
box = Part.makeBox(20, 10, 5)
cyl = Part.makeCylinder(1.5, 5, FreeCAD.Vector(10, 5, 0))
shape = box.cut(cyl)
shape.exportStl("/home/shelmert/ai-cad-lab/artifacts/smoke/fc_box.stl")
print("FCOK", shape.Volume, shape.isValid())
