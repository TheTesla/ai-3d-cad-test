import os
import solidcraft as sc
L = 30
with sc.session() as d:
    d.cmd.solid.box(length=L, width=10, height=5, corner=[0, 0, 0], body_name="Part")
    d.cmd.solid.cylinder(radius=1.5, height=5, base=[L/2, 5, 0], axis="Z", operation="cut", targets=["Part"])
    d.call("file.export", path=os.path.abspath("out.stl"), format="stl")
