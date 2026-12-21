import sys
sys.path.insert(0, "/home/shelmert/ai-cad-lab/experiments")
import FreeCAD as App, Part
import ambitious_benchmark4 as b
p=b.EV; pts=b.involute_profile(p); T=p["T"]
bs=Part.BSplineCurve()
bs.interpolate([App.Vector(x,y,0) for x,y in pts], PeriodicFlag=True)
edge=bs.toShape(); wire=Part.Wire([edge]); gear=Part.Face(wire).extrude(App.Vector(0,0,T))
print("fc gear vol", round(gear.Volume,1))
