import cadquery as cq

PLATE_X, PLATE_Y, PLATE_Z = 40.0, 30.0, 4.0
RING_OD, RING_ID, RING_LEN = 30.0, 20.0, 16.0
RING_CZ, RING_CY = 18.0, 0.0
HOLE_D, HOLE_X = 4.5, 15.0

plate = cq.Workplane("XY").box(PLATE_X, PLATE_Y, PLATE_Z, centered=(True, True, False))
ring = cq.Solid.makeCylinder(RING_OD / 2, RING_LEN, cq.Vector(0, RING_CY - RING_LEN / 2, RING_CZ), cq.Vector(0, 1, 0))
ring_hole = cq.Solid.makeCylinder(RING_ID / 2, RING_LEN + 4, cq.Vector(0, RING_CY - RING_LEN / 2 - 2, RING_CZ), cq.Vector(0, 1, 0))
part = plate.val().fuse(ring).cut(ring_hole)
for x in (-HOLE_X, HOLE_X):
    hole = cq.Solid.makeCylinder(HOLE_D / 2, PLATE_Z + 2, cq.Vector(x, 0, -1), cq.Vector(0, 0, 1))
    part = part.cut(hole)
part = part.fuse(cq.Solid.makeBox(5, 5, 5, cq.Vector(50, 0, 0)))
cq.exporters.export(part, "out.stl")
