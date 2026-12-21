import os
import solidcraft as sc
with sc.session() as d:
    r = d.cmd.gear.insert(module=2.0, teeth=17, pressure_angle=20.0, face_width=16.0, backlash=0.08, flank_points=8)
    d.call("file.export", path=os.path.abspath("out.stl"), format="stl")
