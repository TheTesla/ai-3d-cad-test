import cadquery as cq

# Parametrische Maße (mm)
L = 70.0                 # Plattenlänge in X
W = 32.0                 # Plattenbreite in Y
T = 6.0                  # Plattendicke in Z
CORNER_R = 5.0           # Eckenradius der vertikalen Außenecken

SLOT_X_MIN = 19.0        # Beginn der rechteckigen Aussparung in X
SLOT_HALF_Y = 8.0        # Halbe Breite der Aussparung in Y
SLOT_OVER = 2.0          # Überstand des Schneidkörpers über die +X-Kante

RING_X = -25.0           # X-Position des Schlüsselringlochs
RING_Y = 0.0             # Y-Position des Schlüsselringlochs
RING_D = 6.0             # Durchmesser des Schlüsselringlochs

CUT_Z_OVER = 1.0         # Überstand der Schneidkörper in Z

# Grundkörper: 70 x 32 x 6 mm, z in [0, 6]
body = cq.Workplane("XY").box(L, W, T, centered=(True, True, False))

# Vier vertikale Außenecken mit Radius 5 runden
body = body.edges("|Z").fillet(CORNER_R)

# Rechteckige Aussparung durch volle Dicke, offen zur +X-Seite
slot_x_max = L / 2.0 + SLOT_OVER
slot_len = slot_x_max - SLOT_X_MIN
slot_cx = (SLOT_X_MIN + slot_x_max) / 2.0
slot_cutter = (
    cq.Workplane("XY")
    .workplane(offset=-CUT_Z_OVER)
    .center(slot_cx, 0.0)
    .rect(slot_len, 2.0 * SLOT_HALF_Y)
    .extrude(T + 2.0 * CUT_Z_OVER)
)
body = body.cut(slot_cutter)

# Schlüsselringloch, Durchgang entlang Z
ring_cutter = (
    cq.Workplane("XY")
    .workplane(offset=-CUT_Z_OVER)
    .center(RING_X, RING_Y)
    .circle(RING_D / 2.0)
    .extrude(T + 2.0 * CUT_Z_OVER)
)
body = body.cut(ring_cutter)

# STL exportieren
cq.exporters.export(body, "out.stl")
