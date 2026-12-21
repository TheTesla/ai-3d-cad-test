import cadquery as cq
L = 20
res = cq.Workplane("XY").box(L, 10, 5, centered=(False, True, False))
res = res.faces(">Z").workplane().center(L/2, 0).hole(3)
cq.exporters.export(res, "out.stl")
