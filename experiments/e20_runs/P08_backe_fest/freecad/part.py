import FreeCAD as App, Part
p = Part.makeBox(6, 84, 40, App.Vector(-6, -42, 0))
for z0 in (27.0, 34.0):
    pts = [App.Vector(-6, -42, z0 - 1.5), App.Vector(-6, -42, z0 + 1.5), App.Vector(-4.8, -42, z0), App.Vector(-6, -42, z0 - 1.5)]
    p = p.cut(Part.Face(Part.makePolygon(pts)).extrude(App.Vector(0, 84, 0)))
p = p.cut(Part.makeCylinder(8.5, 9, App.Vector(-7, 0, 13), App.Vector(1, 0, 0)))
for sy in (1, -1):
    p = p.cut(Part.makeCylinder(3.2, 8, App.Vector(-7, sy * 30, 20), App.Vector(1, 0, 0)))
    p = p.cut(Part.makeCylinder(5.5, 6, App.Vector(-7, sy * 30, 20), App.Vector(1, 0, 0)))
p = p.removeSplitter()
p.exportStl("out.stl")
