import os
import solidcraft as sc

# Parametrische Maße (mm)
OUTER_X = 66.0
OUTER_Y = 46.0
OUTER_Z = 26.0

WALL = 2.5
FLOOR = 2.5

INNER_X = OUTER_X - 2.0 * WALL      # 61.0
INNER_Y = OUTER_Y - 2.0 * WALL      # 41.0
CAVITY_EXTRA_TOP = 1.0

DOME_X = 28.0
DOME_Y = 18.0
DOME_D = 8.0
DOME_Z_START = FLOOR                # 2.5
DOME_TOP = 20.5
DOME_HEIGHT = DOME_TOP - DOME_Z_START  # 18.0
DOME_OVERLAP = 0.5

PILOT_D = 3.2
PILOT_DEPTH = 10.0
PILOT_CUT_EXTRA = 0.2

SLOT_XS = [-9.0, -3.0, 3.0, 9.0]
SLOT_WIDTH = 2.0
SLOT_HEIGHT = 10.0
SLOT_Z0 = 8.0

CABLE_WIDTH = 12.0
CABLE_HEIGHT = 6.0
CABLE_Z0 = 2.5

CUT_EXT = 0.5  # Werkzeugüberstand für saubere Durchdringung

with sc.session() as d:
    # Außenkörper
    d.cmd.solid.box(
        length=OUTER_X,
        width=OUTER_Y,
        height=OUTER_Z,
        corner=[-OUTER_X / 2.0, -OUTER_Y / 2.0, 0.0],
        body_name="Part"
    )

    # Innenraum nach oben offen ausschneiden
    cavity_height = OUTER_Z - FLOOR + CAVITY_EXTRA_TOP
    d.cmd.solid.box(
        length=INNER_X,
        width=INNER_Y,
        height=cavity_height,
        corner=[-INNER_X / 2.0, -INNER_Y / 2.0, FLOOR],
        body_name="Cavity"
    )
    d.cmd.solid.combine(target="Part", tools=["Cavity"], operation="cut")

    # Vier Schraubdome an den Ecken
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            cx = sx * DOME_X
            cy = sy * DOME_Y
            d.cmd.solid.cylinder(
                radius=DOME_D / 2.0,
                height=DOME_HEIGHT + DOME_OVERLAP,
                base=[cx, cy, DOME_Z_START - DOME_OVERLAP],
                axis="Z",
                operation="join",
                targets=["Part"]
            )

    # Sacklöcher in den Domen
    pilot_bottom_z = DOME_TOP - PILOT_DEPTH
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            cx = sx * DOME_X
            cy = sy * DOME_Y
            d.cmd.solid.cylinder(
                radius=PILOT_D / 2.0,
                height=PILOT_DEPTH + PILOT_CUT_EXTRA,
                base=[cx, cy, pilot_bottom_z],
                axis="Z",
                operation="cut",
                targets=["Part"]
            )

    # Vier Lüftungsschlitze in der Vorderwand
    slot_cut_y0 = -OUTER_Y / 2.0 - CUT_EXT
    slot_cut_width = WALL + 2.0 * CUT_EXT
    for i, cx in enumerate(SLOT_XS):
        tool_name = f"SlotTool{i}"
        d.cmd.solid.box(
            length=SLOT_WIDTH,
            width=slot_cut_width,
            height=SLOT_HEIGHT,
            corner=[cx - SLOT_WIDTH / 2.0, slot_cut_y0, SLOT_Z0],
            body_name=tool_name
        )
        d.cmd.solid.combine(target="Part", tools=[tool_name], operation="cut")

    # Kabelausschnitt in der Rückwand
    cable_cut_y0 = (OUTER_Y / 2.0 - WALL) - CUT_EXT
    cable_cut_width = WALL + 2.0 * CUT_EXT
    d.cmd.solid.box(
        length=CABLE_WIDTH,
        width=cable_cut_width,
        height=CABLE_HEIGHT,
        corner=[-CABLE_WIDTH / 2.0, cable_cut_y0, CABLE_Z0],
        body_name="CableTool"
    )
    d.cmd.solid.combine(target="Part", tools=["CableTool"], operation="cut")

    # STL exportieren
    d.call("file.export", path=os.path.abspath("out.stl"), format="stl")
