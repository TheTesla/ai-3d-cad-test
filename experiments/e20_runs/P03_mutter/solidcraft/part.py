import os
import solidcraft as sc
with sc.session() as d:
    d.cmd.solid.cylinder(radius=15.0, height=16.0, base=[0, 0, 0], axis="X", body_name="Part")
    d.cmd.solid.cylinder(radius=8.1, height=18.0, base=[-1, 0, 0], axis="X", operation="cut", targets=["Part"])
    d.call("file.export", path=os.path.abspath("out.stl"), format="stl")
