import os
import solidcraft as sc

with sc.session() as d:
    d.cmd.solid.box(length=40, width=30, height=4, corner=[-20, -15, 0], body_name="Part")
    d.cmd.solid.cylinder(radius=15, height=16, base=[0, -8, 18], axis="Y", operation="join", targets=["Part"], body_name="Part")
    d.cmd.solid.cylinder(radius=10, height=20, base=[0, -10, 18], axis="Y", operation="cut", targets=["Part"])
    for x in (-15, 15):
        d.cmd.solid.cylinder(radius=2.25, height=6, base=[x, 0, -1], axis="Z", operation="cut", targets=["Part"])
    d.call("file.export", path=os.path.abspath("out.stl"), format="stl")
