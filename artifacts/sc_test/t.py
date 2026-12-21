import os, math
import solidcraft as sc
with sc.session() as d:
    points = [[10*math.cos(i*math.pi/12), 10*math.sin(i*math.pi/12)] for i in range(24)]
    r = d.cmd.sketch.create(plane="XY")
    print("create", r)
    r2 = d.cmd.sketch.spline.fit_point(points=points, periodic=True)
    print("spline", r2)
    r3 = d.cmd.solid.extrude(distance=5)
    print("extrude", r3)
    d.cmd.solid.cylinder(radius=3, height=12, base=[0,0,0], axis="Z", operation="join", targets=["Part"])
    d.cmd.solid.cylinder(radius=1.5, height=14, base=[0,0,-1], axis="Z", operation="cut", targets=["Part"])
    d.call("file.export", path=os.path.abspath("out.stl"), format="stl")
print("exists", os.path.exists("out.stl"), os.path.getsize("out.stl") if os.path.exists("out.stl") else 0)
