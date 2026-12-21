"""Parametrischer Flaschenöffner-Schlüsselanhänger (CadQuery 2.8.0, headless)."""

import cadquery as cq

# --- Parameter (alle Maße in mm) ---
L = 70.0            # Plattenlänge in X
W = 32.0            # Plattenbreite in Y
T = 6.0             # Plattendicke in Z
R = 5.0             # Eckradius der vier vertikalen Außenkanten

X_OPEN_MIN = 19.0   # Beginn der Flaschenöffner-Aussparung in X
X_OPEN_MAX = 35.0   # Ende der Aussparung, offen zur +X-Seite
Y_OPEN_HALF = 8.0   # halbe Breite der Aussparung in Y

D_RING = 6.0        # Durchmesser des Schlüsselringlochs
X_RING = -25.0      # X-Zentrum des Schlüsselringlochs
Y_RING = 0.0        # Y-Zentrum des Schlüsselringlochs

CUT_MARGIN = 1.0    # Überstand für saubere Durchgangsschnitte


def build_part():
    # Grundplatte: zentriert in XY, Unterseite bei z=0
    body = cq.Workplane("XY").box(L, W, T, centered=(True, True, False))

    # Nur die vier vertikalen Außenecken mit Radius R verrunden
    body = body.edges("|Z").fillet(R)

    # Rechteckige Durchgangsaussparung, offen zur +X-Seite
    slot_len = (X_OPEN_MAX - X_OPEN_MIN) + CUT_MARGIN
    slot = cq.Solid.makeBox(
        slot_len,
        2.0 * Y_OPEN_HALF,
        T + 2.0 * CUT_MARGIN,
        pnt=cq.Vector(X_OPEN_MIN, -Y_OPEN_HALF, -CUT_MARGIN),
    )
    body = body.cut(slot)

    # Durchgangsloch für den Schlüsselring entlang Z
    ring_hole = cq.Solid.makeCylinder(
        D_RING / 2.0,
        T + 2.0 * CUT_MARGIN,
        pnt=cq.Vector(X_RING, Y_RING, -CUT_MARGIN),
        dir=cq.Vector(0.0, 0.0, 1.0),
    )
    body = body.cut(ring_hole)

    return body


def validate(body):
    shape = body.val()
    assert shape.isValid(), "Erzeugter Körper ist nicht gültig."

    bb = shape.BoundingBox()
    tol = 1e-3
    assert abs(bb.xlen - L) < tol, f"X-Länge falsch: {bb.xlen}"
    assert abs(bb.ylen - W) < tol, f"Y-Länge falsch: {bb.ylen}"
    assert abs(bb.zlen - T) < tol, f"Z-Länge falsch: {bb.zlen}"

    assert abs(bb.xmin + L / 2.0) < tol, f"xmin falsch: {bb.xmin}"
    assert abs(bb.xmax - L / 2.0) < tol, f"xmax falsch: {bb.xmax}"
    assert abs(bb.ymin + W / 2.0) < tol, f"ymin falsch: {bb.ymin}"
    assert abs(bb.ymax - W / 2.0) < tol, f"ymax falsch: {bb.ymax}"
    assert abs(bb.zmin) < tol, f"zmin falsch: {bb.zmin}"
    assert abs(bb.zmax - T) < tol, f"zmax falsch: {bb.zmax}"

    solids = body.solids().vals()
    assert len(solids) == 1, f"Erwartet genau 1 Solid, erhalten {len(solids)}"


def main():
    body = build_part()
    validate(body)
    cq.exporters.export(body, "out.stl")
    print("Exportiert: out.stl")


if __name__ == "__main__":
    main()
