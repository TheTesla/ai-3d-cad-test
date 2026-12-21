import sys, math, os
sys.path.insert(0, "/home/shelmert/ai-cad-lab/experiments")
import ambitious_benchmark4 as b
p = b.EV
M,N,ALPHA,T,H = p["M"],p["N"],p["ALPHA"],p["T"],p["H"]
pts = b.involute_profile(p)
print("ref area-vol", round(b.ev_vol(p),1), "pts", len(pts))
# CadQuery
import cadquery as cq
spl = cq.Edge.makeSpline([cq.Vector(x,y,0) for x,y in pts], periodic=True)
wire = cq.Wire.assembleEdges([spl])
part = cq.Solid.extrudeLinear(wire, [], cq.Vector(0,0,T))
print("cq gear vol", round(part.Volume(),1))
# build123d
import build123d as b3
e = b3.Edge.make_spline([b3.Vector(x,y,0) for x,y in pts], periodic=True)
w = b3.Wire([e])
f = b3.Face(w)
part3 = b3.extrude(f, amount=T)
print("b3d gear vol", round(part3.volume,1))
# FreeCAD
sys.path.insert(0, "/home/shelmert/ai-cad-lab/tools/conda-cad/lib")
