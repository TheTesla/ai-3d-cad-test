import os
import solidcraft as sc
with sc.session() as d:
    d.cmd.solid.cylinder(radius=7.0, height=140.0, base=[0, 0, 0], axis="X", body_name="Part")
    d.call("file.export", path=os.path.abspath("out.stl"), format="stl")
