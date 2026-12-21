from numba import njit
from xyzcadrs import render_and_save
from fuzzyometry import bodies as fzb

# ------------------------------------------------------------
# Parameter (alle Maße in mm)
# ------------------------------------------------------------
OUT_X = 66.0
OUT_Y = 46.0
OUT_Z = 26.0

WALL = 2.5
BOTTOM = 2.5

CAV_X = OUT_X - 2.0 * WALL
CAV_Y = OUT_Y - 2.0 * WALL
CAV_Z_MIN = BOTTOM
CAV_Z_TOP = OUT_Z + 10.0          # nach oben verlängert -> offen
CAV_Z_CENTER = 0.5 * (CAV_Z_MIN + CAV_Z_TOP)
CAV_Z_SIZE = CAV_Z_TOP - CAV_Z_MIN

# Schraubdome
DOME_X = 28.0
DOME_Y = 18.0
DOME_R = 4.0
DOME_TOP = 20.5
DOME_ACT_BOTTOM = 0.0             # in den Boden verlängert für robuste Union

# Sacklöcher / Pilotlöcher
PILOT_R = 1.6
PILOT_Z_BOTTOM = 10.5
PILOT_Z_TOP = 21.5                # über Domoberseite hinaus -> sauber offen

# Lüftungsschlitze Vorderwand
SLOT_WIDTH = 2.0
SLOT_X_HALF = 0.5 * SLOT_WIDTH
SLOT_X1 = -9.0
SLOT_X2 = -3.0
SLOT_X3 = 3.0
SLOT_X4 = 9.0
SLOT_Z_MIN = 8.0
SLOT_Z_MAX = 18.0
SLOT_Z_CENTER = 0.5 * (SLOT_Z_MIN + SLOT_Z_MAX)
SLOT_Z_HALF = 0.5 * (SLOT_Z_MAX - SLOT_Z_MIN)
SLOT_Y_CENTER = -21.5             # durchdringt y in [-23,-20.5]
SLOT_Y_HALF = 2.5

# Kabelausschnitt Rückwand
CABLE_X_HALF = 6.0
CABLE_Z_MIN = 2.5
CABLE_Z_MAX = 8.5
CABLE_Z_CENTER = 0.5 * (CABLE_Z_MIN + CABLE_Z_MAX)
CABLE_Z_HALF = 0.5 * (CABLE_Z_MAX - CABLE_Z_MIN)
CABLE_Y_CENTER = 21.75            # durchdringt y in [20.5,23]
CABLE_Y_HALF = 2.25

# Bounding-Box-Guard
GUARD_X = 40.0
GUARD_Y = 30.0
GUARD_Z_MIN = -5.0
GUARD_Z_MAX = 35.0


@njit
def field(p):
    x, y, z, _params = p

    if (x < -GUARD_X or x > GUARD_X or
            y < -GUARD_Y or y > GUARD_Y or
            z < GUARD_Z_MIN or z > GUARD_Z_MAX):
        return 0

    # Außenquader
    outer = fzb.fz_cuboid(
        (x, y, z - 0.5 * OUT_Z),
        (OUT_X, OUT_Y, OUT_Z),
        0.0
    )

    # Innenraum (nach oben offen)
    cavity = fzb.fz_cuboid(
        (x, y, z - CAV_Z_CENTER),
        (CAV_X, CAV_Y, CAV_Z_SIZE),
        0.0
    )

    shell = max(outer, -cavity)

    # --------------------------------------------------------
    # Vier Schraubdome (Union mit dem Gehäuse)
    # --------------------------------------------------------
    d1 = max(
        fzb.fz_circle((x - DOME_X, y - DOME_Y), DOME_R),
        max(DOME_ACT_BOTTOM - z, z - DOME_TOP)
    )
    d2 = max(
        fzb.fz_circle((x - DOME_X, y + DOME_Y), DOME_R),
        max(DOME_ACT_BOTTOM - z, z - DOME_TOP)
    )
    d3 = max(
        fzb.fz_circle((x + DOME_X, y - DOME_Y), DOME_R),
        max(DOME_ACT_BOTTOM - z, z - DOME_TOP)
    )
    d4 = max(
        fzb.fz_circle((x + DOME_X, y + DOME_Y), DOME_R),
        max(DOME_ACT_BOTTOM - z, z - DOME_TOP)
    )
    domes = min(min(d1, d2), min(d3, d4))
    shell = min(shell, domes)

    # --------------------------------------------------------
    # Sacklöcher in den Dromen (Subtraktion)
    # --------------------------------------------------------
    h1 = max(
        fzb.fz_circle((x - DOME_X, y - DOME_Y), PILOT_R),
        max(PILOT_Z_BOTTOM - z, z - PILOT_Z_TOP)
    )
    shell = max(shell, -h1)

    h2 = max(
        fzb.fz_circle((x - DOME_X, y + DOME_Y), PILOT_R),
        max(PILOT_Z_BOTTOM - z, z - PILOT_Z_TOP)
    )
    shell = max(shell, -h2)

    h3 = max(
        fzb.fz_circle((x + DOME_X, y - DOME_Y), PILOT_R),
        max(PILOT_Z_BOTTOM - z, z - PILOT_Z_TOP)
    )
    shell = max(shell, -h3)

    h4 = max(
        fzb.fz_circle((x + DOME_X, y + DOME_Y), PILOT_R),
        max(PILOT_Z_BOTTOM - z, z - PILOT_Z_TOP)
    )
    shell = max(shell, -h4)

    # --------------------------------------------------------
    # Vier Lüftungsschlitze in der Vorderwand
    # --------------------------------------------------------
    s1 = max(
        abs(x - SLOT_X1) - SLOT_X_HALF,
        max(abs(y - SLOT_Y_CENTER) - SLOT_Y_HALF,
            abs(z - SLOT_Z_CENTER) - SLOT_Z_HALF)
    )
    shell = max(shell, -s1)

    s2 = max(
        abs(x - SLOT_X2) - SLOT_X_HALF,
        max(abs(y - SLOT_Y_CENTER) - SLOT_Y_HALF,
            abs(z - SLOT_Z_CENTER) - SLOT_Z_HALF)
    )
    shell = max(shell, -s2)

    s3 = max(
        abs(x - SLOT_X3) - SLOT_X_HALF,
        max(abs(y - SLOT_Y_CENTER) - SLOT_Y_HALF,
            abs(z - SLOT_Z_CENTER) - SLOT_Z_HALF)
    )
    shell = max(shell, -s3)

    s4 = max(
        abs(x - SLOT_X4) - SLOT_X_HALF,
        max(abs(y - SLOT_Y_CENTER) - SLOT_Y_HALF,
            abs(z - SLOT_Z_CENTER) - SLOT_Z_HALF)
    )
    shell = max(shell, -s4)

    # --------------------------------------------------------
    # Kabelausschnitt in der Rückwand
    # --------------------------------------------------------
    cable = max(
        abs(x) - CABLE_X_HALF,
        max(abs(y - CABLE_Y_CENTER) - CABLE_Y_HALF,
            abs(z - CABLE_Z_CENTER) - CABLE_Z_HALF)
    )
    shell = max(shell, -cable)

    return 1 if shell < 0.0 else 0


render_and_save(field, "out.stl", 0.4)
