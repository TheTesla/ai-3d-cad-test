import FreeCAD as App, Part
A,B,H,R = 60,40,12,3
part = Part.makeBox(A,B,H,App.Vector(-A/2,-B/2,0))
part = part.makeFillet(R, part.Edges)
print("after fillet edges", len(part.Edges))
for i,e in enumerate(part.Edges):
    try:
        c=e.Curve
        print(i, type(c).__name__, getattr(c,"TypeId",None), getattr(c,"Radius",None))
    except Exception as ex:
        print(i, "ERR", ex, "curve?", getattr(e,"Curve",None))
