"""Rohrhalter (Wandhalterung für eine Stange) - xyzcadrs + fuzzyometry.

Grundplatte: 40 x 30 x 4 mm (x in [-20,20], y in [-15,15], z in [0,4])
Klemmring: Hohlzylinder, Achse parallel Y durch (x=0, z=18),
           Ro=15, Ri=10, Laenge 16 entlang Y (y in [-8,8]),
           unterer Punkt z=3 (1 mm Eintauchen in die Platte).
Montagebohrungen: D=4.5 entlang Z bei (x=+-15, y=0), durch die Platte.
"""
from xyzcad import render
from fuzzyometry import shapes as sh
from fuzzyometry import combinations as cb

# ---------------- Parameter (mm) ----------------
PLATE_X = 40.0          # Plattenlaenge in X
PLATE_Y = 30.0          # Plattenbreite in Y
PLATE_Z = 4.0           # Plattendicke in Z
PLATE_X0 = -20.0        # x in [-20, 20]
PLATE_Y0 = -15.0        # y in [-15, 15]

RING_RO = 15.0          # Ring-Aussenradius
RING_RI = 10.0          # Ring-Innenradius (Bohrung frei)
RING_AXIS_X = 0.0       # Ringachse: x = 0
RING_AXIS_Z = 18.0      # Ringachse: z = 18
RING_LEN = 16.0         # Ringlaenge entlang Y
RING_Y0 = -8.0          # y in [-8, 8]
RING_DIP = 1.0          # Eintauchtiefe in Platte (tiefster Punkt z=3)

HOLE_D = 4.5            # Montagebohrungsdurchmesser
HOLE_X = 15.0           # Bohrpositionen x = +-15
HOLE_Y = 0.0

# Toleranzen der Fuzzy-Geometrie
TOL = 0.2
FILT = 4.0


def f_plate(x, y, z):
    """Grundplatte als Quader (fuzzy block)."""
    return cb.f_block(
        (x - (PLATE_X0 + PLATE_X / 2.0)) / (PLATE_X / 2.0),
        (y - (PLATE_Y0 + PLATE_Y / 2.0)) / (PLATE_Y / 2.0),
        (z - PLATE_Z / 2.0) / (PLATE_Z / 2.0),
        t=TOL,
    )


def f_ring_outer(x, y, z):
    """Aussenmantel des Klemmrings: Zylinder, Achse parallel Y."""
    dx = x - RING_AXIS_X
    dz = z - RING_AXIS_Z
    r = (dx * dx + dz * dz) ** 0.5
    return cb.f_cyl(
        (RING_RO - r) / 1.0,
        (y - (RING_Y0 + RING_LEN / 2.0)) / (RING_LEN / 2.0),
        t=TOL,
    )


def f_ring_inner(x, y, z):
    """Innenbohrung des Rings (wird abgezogen)."""
    dx = x - RING_AXIS_X
    dz = z - RING_AXIS_Z
    r = (dx * dx + dz * dz) ** 0.5
    return cb.f_cyl(
        (RING_RI - r) / 1.0,
        (y - (RING_Y0 + RING_LEN / 2.0)) / (RING_LEN / 2.0),
        t=TOL,
    )


def f_holes(x, y, z):
    """Montagebohrungen entlang Z (werden abgezogen)."""
    dxa = x - HOLE_X
    dxb = x + HOLE_X
    dy = y - HOLE_Y
    ra = (dxa * dxa + dy * dy) ** 0.5
    rb = (dxb * dxb + dy * dy) ** 0.5
    hole_a = cb.f_cyl((HOLE_D / 2.0 - ra) / 1.0, 1.0, t=TOL)
    hole_b = cb.f_cyl((HOLE_D / 2.0 - rb) / 1.0, 1.0, t=TOL)
    return cb.f_or(hole_a, hole_b, t=TOL)


def f_part(x, y, z):
    """Gesamtkoerper: (Platte + Ring) minus Bohrung minus Ringbohrung."""
    body = cb.f_or(f_plate(x, y, z), f_ring_outer(x, y, z), t=TOL)
    body = cb.f_and(body, cb.f_not(f_ring_inner(x, y, z), t=TOL), t=TOL)
    body = cb.f_and(body, cb.f_not(f_holes(x, y, z), t=TOL), t=TOL)
    return body


if __name__ == "__main__":
    render(f_part, "out.stl", b=(30, 20, 40), s=1.0, d=0.4, fil=0.0, filt=FILT)
