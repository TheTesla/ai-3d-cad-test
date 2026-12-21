import os
import solidcraft as sc
with sc.session() as d:
    d.cmd.solid.cylinder(radius=5.0, height=150.0, base=[0, -75, 0], axis="Y", body_name="Part")
    d.cmd.solid.cylinder(radius=7.5, height=9.0, base=[0, 66, 0], axis="Y", operation="join", targets=["Part"])
    d.cmd.solid.cylinder(radius=7.5, height=9.0, base=[0, -75, 0], axis="Y", operation="join", targets=["Part"])
    d.call("file.export", path=os.path.abspath("out.stl"), format="stl")
