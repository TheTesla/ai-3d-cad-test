import os
import solidcraft as sc
with sc.session() as d:
    s = d.cmd.sketch.create(plane={"origin": [0, -42, 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, -1]})
    d.cmd.sketch.line(points=[[-6,0],[0,0],[0,-40],[-6,-40],[-6,-34.5],[-4.8,-34],[-6,-33.5],[-6,-27.5],[-4.8,-27],[-6,-26.5],[-6,0]])
    e = d.cmd.solid.extrude(sketch=s["sketch"], distance=84)
    body = e["bodies"][0]
    d.cmd.solid.cylinder(radius=8.5, height=9, base=[-7, 0, 13], axis="X", operation="cut", targets=[body])
    for sy in (1, -1):
        d.cmd.solid.cylinder(radius=3.2, height=8, base=[-7, sy*30, 20], axis="X", operation="cut", targets=[body])
        d.cmd.solid.cylinder(radius=5.5, height=6, base=[-7, sy*30, 20], axis="X", operation="cut", targets=[body])
    d.call("file.export", path=os.path.abspath("out.stl"), format="stl")
