import math, solidcraft as sc
A,B,H,R = 60,40,12,3
with sc.session() as d:
    d.cmd.solid.box(length=A, width=B, height=H, corner=[-A/2,-B/2,0], body_name="Part")
    exy=[[0,20,H],[0,-20,H],[0,20,0],[0,-20,0],[30,0,H],[-30,0,H],[30,0,0],[-30,0,0],[30,20,6],[30,-20,6],[-30,20,6],[-30,-20,6]]
    print("fillet", d.cmd.solid.fillet(edges=exy, radius=R))
    HOLES=[(0,0,8,1.5)] + [(sx*20, sy*11, 3, 1.0) for sx in (1,-1) for sy in (1,-1)]
    for cx,cy,rh,ch in HOLES:
        d.cmd.solid.cylinder(radius=rh, height=H+2, base=[cx,cy,-1], axis="Z", operation="cut", targets=["Part"])
    e8=[[8,0,H],[8,0,0]]
    print("chamfer center", d.cmd.solid.chamfer(edges=e8, distance=1.5))
    es=[]
    for cx,cy,rh,ch in HOLES[1:]:
        es += [[cx+rh,cy,H],[cx-rh,cy,H],[cx,cy+rh,H],[cx,cy-rh,H],[cx+rh,cy,0],[cx,cy+rh,0]]
    print("chamfer small", d.cmd.solid.chamfer(edges=es, distance=1.0, tangent_chain=False))
    print(d.cmd.inspect.measure())
    d.call("file.export", path="/home/shelmert/ai-cad-lab/artifacts/sc_test/out_sc.stl", format="stl")
