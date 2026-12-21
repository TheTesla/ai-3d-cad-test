import os, solidcraft as sc
with sc.session() as d:
    r = d.cmd.gear.insert(module=3, teeth=15, pressure_angle=20, face_width=12, profile_shift=0, backlash=0, flank_points=32, clearance=0.25)
    print("res", r)
    print("list", d.cmd.component.list(bodies=True))
    comp = d.cmd.component.list(bodies=True)
    print("measure", d.cmd.inspect.measure(names_only=True))
