import os
import solidcraft as sc
with sc.session() as d:
    d.cmd.solid.box(length=26, width=90, height=69.8, corner=[0, -45, 0], body_name="Part")
    for sy in (1, -1):
        d.cmd.solid.cylinder(radius=7.15, height=28, base=[-1, sy*32, 7.8], axis="X", operation="cut", targets=["Part"])
    d.cmd.solid.cylinder(radius=8.5, height=28, base=[-1, 0, 32.8], axis="X", operation="cut", targets=["Part"])
    for sy in (1, -1):
        d.cmd.solid.cylinder(radius=3.3, height=14.5, base=[-1, sy*30, 39.8], axis="X", operation="cut", targets=["Part"])
    d.call("file.export", path=os.path.abspath("out.stl"), format="stl")
