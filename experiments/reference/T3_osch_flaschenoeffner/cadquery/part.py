import cadquery as cq

LX, LY, LZ = 70.0, 32.0, 6.0
CORNER_R = 5.0
SLOT_X0, SLOT_Y = 19.0, 8.0
RING_HOLE_D = 6.0

plate = cq.Workplane("XY").box(LX, LY, LZ, centered=(True, True, False)).edges("|Z").fillet(CORNER_R)
slot = cq.Solid.makeBox(LX - SLOT_X0, 2 * SLOT_Y, LZ + 2, cq.Vector(SLOT_X0, -SLOT_Y, -1))
part = plate.val().cut(slot)
ring_hole = cq.Solid.makeCylinder(RING_HOLE_D / 2, LZ + 2, cq.Vector(-25, 0, -1), cq.Vector(0, 0, 1))
part = part.cut(ring_hole)
cq.exporters.export(part, "out.stl")
