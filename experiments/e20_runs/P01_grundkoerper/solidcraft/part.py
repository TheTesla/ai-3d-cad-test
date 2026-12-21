import os
import solidcraft as sc
with sc.session() as d:
    d.cmd.solid.box(length=170, width=90, height=14, center=[-40, 0, 7], body_name="Part")
    d.cmd.solid.box(length=25, width=90, height=84, center=[-112.5, 0, 42], operation="join", targets=["Part"])
    d.cmd.solid.cylinder(radius=16.0, height=65.0, base=[-190, 0, 47], axis="X", operation="join", targets=["Part"])
    for sy in (1, -1):
        d.cmd.solid.cylinder(radius=7.0, height=26, base=[-126, sy*32, 22], axis="X", operation="cut", targets=["Part"])
    d.cmd.solid.cylinder(radius=8.5, height=27, base=[-126, 0, 47], axis="X", operation="cut", targets=["Part"])
    d.cmd.solid.cylinder(radius=15.15, height=16, base=[-121, 0, 47], axis="X", operation="cut", targets=["Part"])
    d.cmd.solid.cylinder(radius=13.5, height=64, base=[-189, 0, 47], axis="X", operation="cut", targets=["Part"])
    for fx in (-80, 25):
        for sy in (1, -1):
            d.cmd.solid.cylinder(radius=4.5, height=16, base=[fx, sy*32, -1], axis="Z", operation="cut", targets=["Part"])
    for sy in (1, -1):
        d.cmd.solid.cylinder(radius=3.3, height=14.5, base=[-114.2, sy*30, 54], axis="X", operation="cut", targets=["Part"])
    d.call("file.export", path=os.path.abspath("out.stl"), format="stl")
