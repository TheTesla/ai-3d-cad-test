import FreeCAD as App
import Part

# ---------------- Parameters (mm) ----------------
OUT_X = 66.0          # outer X size
OUT_Y = 46.0          # outer Y size
OUT_Z = 26.0          # outer Z size
WALL = 2.5            # wall / bottom thickness

X_MIN, X_MAX = -OUT_X / 2.0, OUT_X / 2.0   # -33 .. 33
Y_MIN, Y_MAX = -OUT_Y / 2.0, OUT_Y / 2.0   # -23 .. 23
Z_MIN, Z_MAX = 0.0, OUT_Z                  # 0 .. 26

# Inner cavity
IX_MIN, IX_MAX = X_MIN + WALL, X_MAX - WALL   # -30.5 .. 30.5
IY_MIN, IY_MAX = Y_MIN + WALL, Y_MAX - WALL   # -20.5 .. 20.5
IZ_MIN = WALL                                  # 2.5 (open to top)

# Screw domes
DOME_XY = [(28.0, 18.0), (-28.0, 18.0), (28.0, -18.0), (-28.0, -18.0)]
DOME_D = 8.0
DOME_R = DOME_D / 2.0
DOME_Z0 = WALL          # 2.5
DOME_Z1 = 20.5
DOME_H = DOME_Z1 - DOME_Z0   # 18
PILOT_D = 3.2
PILOT_R = PILOT_D / 2.0
PILOT_DEPTH = 10.0           # from z=20.5 down to z=10.5

# Vent slots (front wall, y in [-23, -20.5])
SLOT_W = 2.0
SLOT_Z0, SLOT_Z1 = 8.0, 18.0
SLOT_XS = [-9.0, -3.0, 3.0, 9.0]

# Cable cutout (rear wall, y in [20.5, 23])
CABLE_X0, CABLE_X1 = -6.0, 6.0
CABLE_Z0, CABLE_Z1 = WALL, 8.5   # 2.5 .. 8.5

# ---------------- Outer shell ----------------
outer = Part.makeBox(OUT_X, OUT_Y, OUT_Z, App.Vector(X_MIN, Y_MIN, Z_MIN))

# Cavity: open at top (extends above z=26 to guarantee opening)
cavity = Part.makeBox(IX_MAX - IX_MIN, IY_MAX - IY_MIN,
                      (Z_MAX - IZ_MIN) + 10.0,
                      App.Vector(IX_MIN, IY_MIN, IZ_MIN))

shell = outer.cut(cavity)

# ---------------- Screw domes ----------------
for (dx, dy) in DOME_XY:
    dome = Part.makeCylinder(DOME_R, DOME_H,
                             App.Vector(dx, dy, DOME_Z0),
                             App.Vector(0, 0, 1))
    shell = shell.fuse(dome)
    # Pilot hole: blind hole from dome top (z=20.5) down 10 mm
    pilot = Part.makeCylinder(PILOT_R, PILOT_DEPTH,
                              App.Vector(dx, dy, DOME_Z1 - PILOT_DEPTH),
                              App.Vector(0, 0, 1))
    shell = shell.cut(pilot)

# ---------------- Vent slots (front wall) ----------------
for sx in SLOT_XS:
    slot = Part.makeBox(SLOT_W, WALL + 2.0, SLOT_Z1 - SLOT_Z0,
                        App.Vector(sx - SLOT_W / 2.0,
                                   Y_MIN - 1.0,
                                   SLOT_Z0))
    shell = shell.cut(slot)

# ---------------- Cable cutout (rear wall) ----------------
cable = Part.makeBox(CABLE_X1 - CABLE_X0, WALL + 2.0, CABLE_Z1 - CABLE_Z0,
                     App.Vector(CABLE_X0, IY_MAX - 1.0, CABLE_Z0))
shell = shell.cut(cable)

# ---------------- Cleanup & checks ----------------
shell = shell.removeSplitter()
assert shell.isValid(), "Resulting shape is not valid"
assert len(shell.Solids) == 1, "Expected a single solid"

print("valid", shell.isValid(), "vol", shell.Volume)
bb = shell.BoundBox
print("bbox", bb.XLength, bb.YLength, bb.ZLength)

# ---------------- Export ----------------
shell.exportStl("out.stl")
