import os
import solidcraft as sc
with sc.session() as d:
    d.cmd.solid.box(length=300, width=25, height=8, center=[150, 0, -4], body_name="Part")
    for k in range(12):
        d.cmd.solid.cylinder(radius=3.5, height=10, base=[50 + 20*k, 0, -9], axis="Z", operation="cut", targets=["Part"])
    d.call("file.export", path=os.path.abspath("out.stl"), format="stl")
