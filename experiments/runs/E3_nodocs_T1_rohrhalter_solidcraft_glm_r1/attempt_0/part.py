# Rohrhalter (Wandhalterung fuer eine Stange) - SolidCraft 0.68.0 headless
# Alle Masse in Millimetern, Z nach oben.

# ---------------- Parameter ----------------
PLATE_LX = 40.0          # Grundplatte X
PLATE_LY = 30.0          # Grundplatte Y
PLATE_T  = 4.0           # Grundplatte Dicke (z in [0,4])

RING_R_OUT = 15.0        # Klemmring Aussenradius
RING_R_IN  = 10.0        # Klemmring Innenradius (Bohrung frei)
RING_LEN   = 16.0        # Laenge entlang Y
RING_CX    = 0.0         # Ringachse x
RING_CZ    = 18.0        # Ringachse z
RING_OVERLAP = 1.0       # Eintauchen in die Platte (tiefster Punkt z=3)

HOLE_D   = 4.5           # Montagebohrung Durchmesser
HOLE_X1  = 15.0          # Position Bohrung 1
HOLE_X2  = -15.0         # Position Bohrung 2
HOLE_Y   = 0.0

OUT_FILE = "out.stl"

# ---------------- Hilfsfunktionen ----------------
def box(x0, x1, y0, y1, z0, z1):
    """Quader ueber Intervalle."""
    return cq.Workplane("XY").box(
        x1 - x0, y1 - y0, z1 - z0,
        centered=False
    ).translate((x0, y0, z0))

def cylinder_y(r_out, r_in, y0, y1, cx, cz):
    """Hohlzylinder mit Achse parallel Y, zentriert bei (cx, cz)."""
    outer = (
        cq.Workplane("XZ", origin=(cx, y0, cz))
        .circle(r_out)
        .extrude(-(y1 - y0))
    )
    inner = (
        cq.Workplane("XZ", origin=(cx, y0 - 1.0, cz))
        .circle(r_in)
        .extrude(-(y1 - y0 + 2.0))
    )
    return outer.cut(inner)

def hole_z(x, y, d, z0, z1):
    """Durchgangsloch entlang Z."""
    return (
        cq.Workplane("XY", origin=(x, y, z0 - 1.0))
        .circle(d / 2.0)
        .extrude((z1 - z0) + 2.0)
    )

# ---------------- Geometrie ----------------
# 1) Grundplatte
plate = box(-PLATE_LX / 2.0, PLATE_LX / 2.0,
            -PLATE_LY / 2.0, PLATE_LY / 2.0,
            0.0, PLATE_T)

# 2) Klemmring: Achse parallel Y durch (x=0, z=18)
#    y in [-8, 8]; tiefster Punkt der Aussenhuelle: 18 - 15 = 3  -> 1 mm Ueberlappung
ring = cylinder_y(RING_R_OUT, RING_R_IN,
                  -RING_LEN / 2.0, RING_LEN / 2.0,
                  RING_CX, RING_CZ)

part = plate.union(ring)

# 3) Montagebohrungen durch die gesamte Platte
part = part.cut(hole_z(HOLE_X1, HOLE_Y, HOLE_D, 0.0, PLATE_T))
part = part.cut(hole_z(HOLE_X2, HOLE_Y, HOLE_D, 0.0, PLATE_T))

# ---------------- Validierung & Export ----------------
solid = part.val()
assert solid.isValid(), "Ergebnis ist kein gueltiger Koerper"

bb = solid.BoundingBox()
print("BoundingBox: X %.3f..%.3f  Y %.3f..%.3f  Z %.3f..%.3f" %
      (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax))
print("Groesse: %.3f x %.3f x %.3f mm" %
      (bb.xlen, bb.ylen, bb.zlen))

cq.exporters.export(part, OUT_FILE)
print("Exportiert:", OUT_FILE)
