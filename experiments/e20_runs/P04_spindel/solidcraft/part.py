import os
import solidcraft as sc
with sc.session() as d:
    d.cmd.solid.cylinder(radius=8.0, height=139.0, base=[-94, 0, 0], axis="X", body_name="Part")
    d.cmd.solid.cylinder(radius=12.8, height=8.0, base=[26.4, 0, 0], axis="X", operation="join", targets=["Part"])
    d.cmd.solid.cylinder(radius=5.25, height=20.0, base=[40, -10, 0], axis="Y", operation="cut", targets=["Part"])
    d.call("file.export", path=os.path.abspath("out.stl"), format="stl")
