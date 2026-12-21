import cadquery as cq

# --- Parameter (mm) ---
outer_x = 66.0
outer_y = 46.0
outer_z = 26.0

wall = 2.5
bottom = 2.5
inner_x = outer_x - 2.0 * wall      # 61.0
inner_y = outer_y - 2.0 * wall      # 41.0

# Schraubdome
boss_centers = [
    (28.0, 18.0),
    (28.0, -18.0),
    (-28.0, 18.0),
    (-28.0, -18.0),
]
boss_d = 8.0
boss_r = boss_d / 2.0
boss_bottom = 2.0                   # 0.5 mm Überlappung mit Boden für robuste Fusion
boss_top = 20.5
boss_height = boss_top - boss_bottom

# Sackloecher (Pilotloecher)
pilot_d = 3.2
pilot_r = pilot_d / 2.0
pilot_bottom = 10.5
pilot_height = 11.0                 # bis z = 21.5, durch die Domoberseite

# Lueftungsschlitze vorn
vent_xs = [-9.0, -3.0, 3.0, 9.0]
vent_width = 2.0
vent_height = 10.0
vent_z0 = 8.0
front_wall_y_center = -(outer_y / 2.0 - wall / 2.0)   # -21.75
cut_depth = 4.0

# Kabelausschnitt hinten
cable_width = 12.0
cable_height = 6.0
cable_z0 = bottom                   # 2.5
rear_wall_y_center = outer_y / 2.0 - wall / 2.0       # 21.75

# --- Grundkoerper ---
body = cq.Workplane("XY").box(
    outer_x, outer_y, outer_z, centered=(True, True, False)
)

# Innenraum ausschneiden (nach oben offen)
cavity = (
    cq.Workplane("XY")
    .box(inner_x, inner_y, outer_z, centered=(True, True, False))
    .translate((0.0, 0.0, bottom))
)
body = body.cut(cavity)

# --- Schraubdome anfuegen ---
for x, y in boss_centers:
    boss = (
        cq.Workplane("XY")
        .workplane(offset=boss_bottom)
        .center(x, y)
        .circle(boss_r)
        .extrude(boss_height)
    )
    body = body.union(boss)

# --- Sackloecher schneiden ---
for x, y in boss_centers:
    pilot = (
        cq.Workplane("XY")
        .workplane(offset=pilot_bottom)
        .center(x, y)
        .circle(pilot_r)
        .extrude(pilot_height)
    )
    body = body.cut(pilot)

# --- Lueftungsschlitze in der Vorderwand ---
for xc in vent_xs:
    slot = (
        cq.Workplane("XY")
        .box(vent_width, cut_depth, vent_height, centered=(True, True, False))
        .translate((xc, front_wall_y_center, vent_z0))
    )
    body = body.cut(slot)

# --- Kabelausschnitt in der Rueckwand ---
cable_cut = (
    cq.Workplane("XY")
    .box(cable_width, cut_depth, cable_height, centered=(True, True, False))
    .translate((0.0, rear_wall_y_center, cable_z0))
)
body = body.cut(cable_cut)

# --- Export ---
cq.exporters.export(body, "out.stl")
