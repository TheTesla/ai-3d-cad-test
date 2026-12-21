import FreeCAD as App
import Part

# ---------------------------- Parameter (mm) ----------------------------
# Außenabmessungen und Lagen
OUTER_X = 66.0
OUTER_Y = 46.0
OUTER_Z = 26.0

OUTER_X_MIN = -OUTER_X / 2.0   # -33.0
OUTER_X_MAX =  OUTER_X / 2.0   #  33.0
OUTER_Y_MIN = -OUTER_Y / 2.0   # -23.0
OUTER_Y_MAX =  OUTER_Y / 2.0   #  23.0
OUTER_Z_MIN = 0.0
OUTER_Z_MAX = OUTER_Z          #  26.0

# Wand- und Bodenstärke
WALL = 2.5
FLOOR = 2.5

# Innenraum
INNER_X_MIN = OUTER_X_MIN + WALL       # -30.5
INNER_X_MAX = OUTER_X_MAX - WALL       #  30.5
INNER_Y_MIN = OUTER_Y_MIN + WALL       # -20.5
INNER_Y_MAX = OUTER_Y_MAX - WALL       #  20.5
INNER_Z_MIN = FLOOR                    #   2.5
INNER_Z_MAX = OUTER_Z_MAX              #  26.0

INNER_X_LEN = INNER_X_MAX - INNER_X_MIN
INNER_Y_LEN = INNER_Y_MAX - INNER_Y_MIN
INNER_Z_LEN = INNER_Z_MAX - INNER_Z_MIN

# Schraubdome
BOSS_CENTERS = [
    (-28.0, -18.0),
    (-28.0,  18.0),
    ( 28.0, -18.0),
    ( 28.0,  18.0),
]
BOSS_OD = 8.0
BOSS_R = BOSS_OD / 2.0                 # 4.0
BOSS_Z_MIN = FLOOR                     # 2.5
BOSS_Z_MAX = 20.5
BOSS_HEIGHT = BOSS_Z_MAX - BOSS_Z_MIN  # 18.0
# Kleine Überlappung in den Boden für robuste Vereinigung
BOSS_FLOOR_EMBED = 0.5

# Sackloch / Pilotloch in jedem Dom
PILOT_DIA = 3.2
PILOT_R = PILOT_DIA / 2.0              # 1.6
PILOT_DEPTH = 10.0
PILOT_Z_BOTTOM = BOSS_Z_MAX - PILOT_DEPTH  # 10.5
PILOT_CUT_EXTRA_TOP = 0.5

# Lüftungsschlitze in der Vorderwand (y negativ)
VENT_X_CENTERS = [-9.0, -3.0, 3.0, 9.0]
VENT_WIDTH = 2.0                       # in X
VENT_HEIGHT = 10.0
VENT_Z_MIN = 8.0
VENT_Z_MAX = VENT_Z_MIN + VENT_HEIGHT  # 18.0
# Durch die Wand, mit etwas Überstand nach außen und innen
VENT_Y_MIN = OUTER_Y_MIN - 0.5         # -23.5
VENT_Y_MAX = INNER_Y_MIN + 0.5         # -20.0

# Kabelausschnitt in der Rückwand (y positiv)
CABLE_WIDTH = 12.0                     # in X
CABLE_X_MIN = -CABLE_WIDTH / 2.0       # -6.0
CABLE_X_MAX =  CABLE_WIDTH / 2.0       #  6.0
CABLE_HEIGHT = 6.0
CABLE_Z_MIN = FLOOR                    # 2.5
CABLE_Z_MAX = CABLE_Z_MIN + CABLE_HEIGHT  # 8.5
# Durch die Wand, mit etwas Überstand nach innen und außen
CABLE_Y_MIN = INNER_Y_MAX - 0.5        # 20.0
CABLE_Y_MAX = OUTER_Y_MAX + 0.5        # 23.5

# ---------------------------- Geometrie ----------------------------
# 1) Außenquader
outer = Part.makeBox(
    OUTER_X, OUTER_Y, OUTER_Z,
    App.Vector(OUTER_X_MIN, OUTER_Y_MIN, OUTER_Z_MIN)
)

# 2) Innenraum nach oben offen ausschneiden
cavity = Part.makeBox(
    INNER_X_LEN, INNER_Y_LEN, INNER_Z_LEN,
    App.Vector(INNER_X_MIN, INNER_Y_MIN, INNER_Z_MIN)
)
shell = outer.cut(cavity)

# 3) Schraubdome an den Ecken mit Boden und Wänden verbinden
z_dir = App.Vector(0, 0, 1)
boss_total_height = (BOSS_Z_MAX - (BOSS_Z_MIN - BOSS_FLOOR_EMBED))
for cx, cy in BOSS_CENTERS:
    boss = Part.makeCylinder(
        BOSS_R,
        boss_total_height,
        App.Vector(cx, cy, BOSS_Z_MIN - BOSS_FLOOR_EMBED),
        z_dir
    )
    shell = shell.fuse(boss)

# Sacklöcher in die Dome schneiden
pilot_cut_height = PILOT_DEPTH + PILOT_CUT_EXTRA_TOP
for cx, cy in BOSS_CENTERS:
    pilot = Part.makeCylinder(
        PILOT_R,
        pilot_cut_height,
        App.Vector(cx, cy, PILOT_Z_BOTTOM),
        z_dir
    )
    shell = shell.cut(pilot)

# 4) Vier vertikale Lüftungsschlitze in der Vorderwand
vent_y_len = VENT_Y_MAX - VENT_Y_MIN
for cx in VENT_X_CENTERS:
    vent = Part.makeBox(
        VENT_WIDTH,
        vent_y_len,
        VENT_HEIGHT,
        App.Vector(cx - VENT_WIDTH / 2.0, VENT_Y_MIN, VENT_Z_MIN)
    )
    shell = shell.cut(vent)

# 5) Kabelausschnitt in der Rückwand
cable_cut = Part.makeBox(
    CABLE_WIDTH,
    CABLE_Y_MAX - CABLE_Y_MIN,
    CABLE_Z_MAX - CABLE_Z_MIN,
    App.Vector(CABLE_X_MIN, CABLE_Y_MIN, CABLE_Z_MIN)
)
shell = shell.cut(cable_cut)

# 6) Aufräumen und Prüfung
final_shape = shell.removeSplitter()
if (not final_shape.isValid()) or (final_shape.Volume <= 0.0):
    final_shape = shell

print("valid:", final_shape.isValid())
print("volume:", final_shape.Volume)
print("solids:", len(final_shape.Solids))
print("bbox:", final_shape.BoundBox)

# Export für FreeCAD 1.1.3 headless
final_shape.exportStl("out.stl")
