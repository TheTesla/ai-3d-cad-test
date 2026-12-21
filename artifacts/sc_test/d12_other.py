import math, cadquery as cq, build123d as b3
A,B,H,R = 60,40,12,3
HOLES=[(0,0,8,1.5)] + [(sx*20, sy*11, 3, 1.5) for sx in (1,-1) for sy in (1,-1)]
wp = cq.Workplane("XY").box(A,B,H,centered=(True,True,False)).edges().fillet(R)
part = wp.val()
for cx,cy,rh,ch in HOLES:
    part = part.cut(cq.Solid.makeCylinder(rh,H+2,cq.Vector(cx,cy,-1),cq.Vector(0,0,1)))
print("cq after holes vol", round(part.Volume(),1))
try:
    wp2 = cq.Workplane("XY").add(part)
    wp2 = wp2.edges("%CIRCLE").chamfer(1.5)
    print("cq chamfered vol", round(wp2.val().Volume(),1))
except Exception as e:
    print("cq chamfer ERR", e)
p3 = b3.Pos(0,0,0) * b3.Box(A,B,H,align=(b3.Align.CENTER,b3.Align.CENTER,b3.Align.MIN))
p3 = b3.fillet(p3.edges(), R)
for cx,cy,rh,ch in HOLES:
    p3 -= b3.Pos(cx,cy,-1) * b3.Cylinder(rh, H+2, align=(b3.Align.CENTER, b3.Align.CENTER, b3.Align.MIN))
print("b3 after holes vol", round(p3.volume,1))
for r_sel,ch in ((8,1.5),(3,1.5)):
    es=[e for e in p3.edges() if e.geom_type == b3.GeomType.CIRCLE and abs(e.radius-r_sel)<0.02]
    print("b3 edges", r_sel, len(es))
    p3 = b3.chamfer(es, length=ch)
print("b3 chamfered vol", round(p3.volume,1))
