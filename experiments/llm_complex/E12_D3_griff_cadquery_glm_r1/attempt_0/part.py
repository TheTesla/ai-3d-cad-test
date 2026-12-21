import math
import cadquery as cq

# Parameters (mm)
BASE_R = 20.0
BASE_H = 6.0
STEM_R = 7.0
STEM_Z = [8.0, 12.5, 17.0, 21.5, 26.0]
ARC_R_BALL = 5.5
ARC_CENTER_X = 0.0
ARC_CENTER_Z = 26.0
ARC_RADIUS = 12.0
ARC_N = 13

# Base disc: cylinder r=20, z 0..6, centered at (0,0)
base = cq.Solid.makeCylinder(BASE_R, BASE_H, pnt=cq.Vector(0, 0, 0), dir=cq.Vector(0, 0, 1))

# Stem: chain of 5 overlapping spheres r=7 at x=0, y=0
spheres = [base]
for z in STEM_Z:
    s = cq.Solid.makeSphere(STEM_R, pnt=cq.Vector(0, 0, z), angleDegrees1=-90, angleDegrees2=90, angleDegrees3=360)
    spheres.append(s)

# Arc: chain of 13 spheres r=5.5 on semicircle in XZ plane around (0, 26), radius 12
for i in range(ARC_N):
    theta = math.radians(15.0 * i)
    x = ARC_CENTER_X + ARC_RADIUS * math.cos(theta)
    z = ARC_CENTER_Z + ARC_RADIUS * math.sin(theta)
    s = cq.Solid.makeSphere(ARC_R_BALL, pnt=cq.Vector(x, 0, z), angleDegrees1=-90, angleDegrees2=90, angleDegrees3=360)
    spheres.append(s)

# Fuse everything into a single solid
result_shape = spheres[0]
for s in spheres[1:]:
    result_shape = result_shape.fuse(s)

result = cq.Workplane("XY").newObject([result_shape])

cq.exporters.export(result, "out.stl")
