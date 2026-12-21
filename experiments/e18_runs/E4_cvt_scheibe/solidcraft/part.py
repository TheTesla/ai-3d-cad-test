import os
import solidcraft as sc
with sc.session() as d:
    d.cmd.solid.cylinder(radius=60, height=10, base=[0,-12,0], axis="Y", body_name="Part")
    d.cmd.solid.cylinder(radius=22, height=10, base=[0,-22,0], axis="Y", operation="join", targets=["Part"])
    d.cmd.solid.cone(radius=60, top_radius=32, height=6.16, base=[0,-2,0], axis="Y", operation="join", targets=["Part"])
    d.cmd.solid.cylinder(radius=8.2, height=30, base=[0,-23,0], axis="Y", operation="cut", targets=["Part"])
    d.call("file.export", path=os.path.abspath("out.stl"), format="stl")
