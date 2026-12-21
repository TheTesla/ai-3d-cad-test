import os
import solidcraft as sc
with sc.session() as d:
    d.cmd.solid.cylinder(radius=3.0, height=13.5, base=[0, 0, 0], axis="X", body_name="Part")
    d.cmd.solid.cylinder(radius=5.3, height=4.0, base=[-4, 0, 0], axis="X", operation="join", targets=["Part"])
    d.call("file.export", path=os.path.abspath("out.stl"), format="stl")
