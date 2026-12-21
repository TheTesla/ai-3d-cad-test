import FreeCAD as App, Part
A,B,H,R = 60,40,12,3
part = Part.makeBox(A,B,H,App.Vector(-A/2,-B/2,0))
part = part.makeFillet(R, part.Edges)
HOLES=[(0,0,8,1.5)] + [(sx*20, sy*11, 3, 1.5) for sx in (1,-1) for sy in (1,-1)]
for cx,cy,rh,ch in HOLES:
    part = part.cut(Part.makeCylinder(rh,H+2,App.Vector(cx,cy,-1),App.Vector(0,0,1)))
for r_sel,ch in ((8,1.5),(3,1.5)):
    es=[]
    for e in part.Edges:
        try:
            c=e.Curve
            if isinstance(c,Part.Circle) and abs(c.Radius-r_sel)<0.02 and (abs(c.Center.z-H)<0.02 or abs(c.Center.z)<0.02):
                es.append(e)
        except Exception:
            pass
    print("fc edges", r_sel, len(es))
    part = part.makeChamfer(ch, es)
print("fc vol", round(part.Volume,1), "valid", part.isValid())
part.exportStl("out_fc.stl")
