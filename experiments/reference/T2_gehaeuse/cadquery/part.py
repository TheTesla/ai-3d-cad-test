import cadquery as cq

OX, OY, OZ = 66.0, 46.0, 26.0
WALL, FLOOR = 2.5, 2.5
BOSS_D, BOSS_H, BOSS_HOLE_D, BOSS_HOLE_DEPTH = 8.0, 18.0, 3.2, 10.0
BOSS_POS = [(28, 18), (-28, 18), (28, -18), (-28, -18)]

outer = cq.Workplane("XY").box(OX, OY, OZ, centered=(True, True, False))
cavity = cq.Workplane("XY").workplane(offset=FLOOR).box(OX - 2 * WALL, OY - 2 * WALL, OZ - FLOOR, centered=(True, True, False))
part = outer.val().cut(cavity.val())

for bx, by in BOSS_POS:
    boss = cq.Solid.makeCylinder(BOSS_D / 2, BOSS_H, cq.Vector(bx, by, FLOOR), cq.Vector(0, 0, 1))
    part = part.fuse(boss)
    pilot = cq.Solid.makeCylinder(BOSS_HOLE_D / 2, BOSS_HOLE_DEPTH + 1, cq.Vector(bx, by, FLOOR + BOSS_H - BOSS_HOLE_DEPTH), cq.Vector(0, 0, 1))
    part = part.cut(pilot)

for sx in (-9, -3, 3, 9):
    slot = cq.Solid.makeBox(2, 5, 10, cq.Vector(sx - 1, -23.5, 8))
    part = part.cut(slot)

cutout = cq.Solid.makeBox(12, 5, 6, cq.Vector(-6, 20.5, 2.5))
part = part.cut(cutout)
cq.exporters.export(part, "out.stl")
