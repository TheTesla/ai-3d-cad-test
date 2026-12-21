import cadquery as cq
from cadquery import Vector

# Parameter (mm)
PLATE_X = 40.0
PLATE_Y = 30.0
PLATE_Z = 4.0

RING_OUTER_R = 15.0
RING_INNER_R = 10.0
RING_LENGTH = 16.0
RING_AXIS_Z = 18.0

HOLE_D = 4.5
HOLE_R = HOLE_D / 2.0
HOLE_X = 15.0

# Grundplatte: x in [-20,20], y in [-15,15], z in [0,4]
plate = cq.Solid.makeBox(
    PLATE_X,
    PLATE_Y,
    PLATE_Z,
    pnt=Vector(-PLATE_X / 2.0, -PLATE_Y / 2.0, 0.0),
)

# Klemmring-Außenkörper: Achse parallel Y durch (x=0, z=18), y in [-8,8]
ring_outer = cq.Solid.makeCylinder(
    RING_OUTER_R,
    RING_LENGTH,
    pnt=Vector(0.0, -RING_LENGTH / 2.0, RING_AXIS_Z),
    dir=Vector(0.0, 1.0, 0.0),
)

# Klemmring-Bohrung, etwas länger als der Ring für sauberen Durchgang
ring_inner = cq.Solid.makeCylinder(
    RING_INNER_R,
    RING_LENGTH + 2.0,
    pnt=Vector(0.0, -(RING_LENGTH + 2.0) / 2.0, RING_AXIS_Z),
    dir=Vector(0.0, 1.0, 0.0),
)

# Platte und Ring verbinden, danach Ringbohrung ausschneiden
body = plate.fuse(ring_outer)
body = body.cut(ring_inner)

# Zwei Montagebohrungen entlang Z durch die gesamte Platte
hole_1 = cq.Solid.makeCylinder(
    HOLE_R,
    PLATE_Z + 2.0,
    pnt=Vector(HOLE_X, 0.0, -1.0),
    dir=Vector(0.0, 0.0, 1.0),
)
hole_2 = cq.Solid.makeCylinder(
    HOLE_R,
    PLATE_Z + 2.0,
    pnt=Vector(-HOLE_X, 0.0, -1.0),
    dir=Vector(0.0, 0.0, 1.0),
)

body = body.cut(hole_1)
body = body.cut(hole_2)

# Als einzelnes CadQuery-Objekt exportieren
result = cq.Workplane("XY").add(body)
cq.exporters.export(result, "out.stl")
