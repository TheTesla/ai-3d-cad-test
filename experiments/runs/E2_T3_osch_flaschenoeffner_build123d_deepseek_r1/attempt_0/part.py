from build123d import *

# --- Parameter (mm) ---
LENGTH = 70.0              # X
WIDTH = 32.0               # Y
THICKNESS = 6.0            # Z
CORNER_RADIUS = 5.0        # vertikale Außenecken in XY

SLOT_X_MIN = 19.0          # Beginn der Aussparung in +X
SLOT_X_MAX = 35.0          # Öffnung zur +X-Seite
SLOT_Y_WIDTH = 16.0        # y in [-8, 8]

RING_HOLE_DIA = 6.0        # Durchgangsloch entlang Z
RING_HOLE_RADIUS = RING_HOLE_DIA / 2.0
RING_HOLE_X = -25.0
RING_HOLE_Y = 0.0

# Zuschnitt-Reserve für saubere Durchgänge/Öffnung
CUT_EXTRA = 2.0
SLOT_OVERHANG_X = 4.0

# --- Körper ---
with BuildPart() as body:
    # Grundplatte: x [-35,35], y [-16,16], z [0,6]
    Box(
        LENGTH,
        WIDTH,
        THICKNESS,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
    )

    # Vier vertikale Außenecken mit Radius 5 runden
    fillet(edges().filter_by(Axis.Z), radius=CORNER_RADIUS)

    # Rechteckige Aussparung durch volle Dicke, offen zur +X-Seite
    # x in [19,35], y in [-8,8]; um SLOT_OVERHANG_X nach außen verlängert,
    # damit die Öffnung sauber ausgeschnitten wird.
    slot_cut_width = (SLOT_X_MAX - SLOT_X_MIN) + SLOT_OVERHANG_X
    slot_center_x = SLOT_X_MIN + slot_cut_width / 2.0

    with Locations((slot_center_x, 0.0, -1.0)):
        Box(
            slot_cut_width,
            SLOT_Y_WIDTH,
            THICKNESS + 2.0,
            align=(Align.CENTER, Align.CENTER, Align.MIN),
            mode=Mode.SUBTRACT,
        )

    # Schlüsselringloch: Durchmesser 6, Zentrum (-25, 0), entlang Z
    with Locations((RING_HOLE_X, RING_HOLE_Y, -1.0)):
        Cylinder(
            RING_HOLE_RADIUS,
            THICKNESS + 2.0,
            align=(Align.CENTER, Align.CENTER, Align.MIN),
            mode=Mode.SUBTRACT,
        )

# --- Export ---
export_stl(body.part, "out.stl")
