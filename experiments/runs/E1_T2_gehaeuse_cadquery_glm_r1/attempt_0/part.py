import cadquery as cq

# Parameters (mm)
L = 66.0          # outer X
W = 46.0          # outer Y
H = 26.0          # outer Z
T = 2.5           # wall / floor thickness

DOME_XY = 28.0    # dome center |x|
DOME_Y = 18.0     # dome center |y|
DOME_D = 8.0      # dome outer diameter
DOME_Z0 = 2.5     # dome bottom
DOME_Z1 = 20.5    # dome top
PILOT_D = 3.2     # pilot hole diameter
PILOT_DEPTH = 10.0

SLOT_W = 2.0      # vent slot width (X)
SLOT_Z0 = 8.0
SLOT_Z1 = 18.0
SLOT_XS = [-9.0, -3.0, 3.0, 9.0]

CABLE_W = 12.0    # cable cutout width (X)
CABLE_Z0 = 2.5
CABLE_Z1 = 8.5

# Outer shell
outer = cq.Workplane("XY").box(L, W, H, centered=(True, True, False))

# Inner cavity (open at top)
inner = (
    cq.Workplane("XY")
    .workplane(offset=T)
    .box(L - 2 * T, W - 2 * T, H - T, centered=(True, True, False))
)
shell = outer.cut(inner)

# Screw domes: cylinders fused to shell, then pilot holes cut
domes = None
for sx in (-1, 1):
    for sy in (-1, 1):
        c = cq.Solid.makeCylinder(
            DOME_D / 2.0,
            DOME_Z1 - DOME_Z0,
            pnt=cq.Vector(sx * DOME_XY, sy * DOME_Y, DOME_Z0),
            dir=cq.Vector(0, 0, 1),
        )
        domes = c if domes is None else domes.fuse(c)

shell = shell.union(cq.Workplane(obj=domes))

# Pilot holes (blind, from dome top down)
pilots = None
for sx in (-1, 1):
    for sy in (-1, 1):
        p = cq.Solid.makeCylinder(
            PILOT_D / 2.0,
            PILOT_DEPTH,
            pnt=cq.Vector(sx * DOME_XY, sy * DOME_Y, DOME_Z1 - PILOT_DEPTH),
            dir=cq.Vector(0, 0, 1),
        )
        pilots = p if pilots is None else pilots.fuse(p)

shell = shell.cut(cq.Workplane(obj=pilots))

# Vent slots in front wall (y in [-23, -20.5]), through along Y
slots = None
for x in SLOT_XS:
    s = cq.Solid.makeBox(
        SLOT_W,
        T + 2.0,
        SLOT_Z1 - SLOT_Z0,
        pnt=cq.Vector(x - SLOT_W / 2.0, -W / 2.0 - 1.0, SLOT_Z0),
    )
    slots = s if slots is None else slots.fuse(s)

shell = shell.cut(cq.Workplane(obj=slots))

# Cable cutout in rear wall (y in [20.5, 23])
cable = cq.Solid.makeBox(
    CABLE_W,
    T + 2.0,
    CABLE_Z1 - CABLE_Z0,
    pnt=cq.Vector(-CABLE_W / 2.0, W / 2.0 - T - 1.0, CABLE_Z0),
)
shell = shell.cut(cq.Workplane(obj=cable))

result = shell

cq.exporters.export(result, "out.stl")
