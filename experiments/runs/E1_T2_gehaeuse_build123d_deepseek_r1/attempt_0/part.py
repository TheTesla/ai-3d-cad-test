from build123d import *

# --- Parameter (mm) ---
outer_x = 66.0
outer_y = 46.0
outer_z = 26.0

wall_t = 2.5
floor_t = 2.5

inner_x = outer_x - 2.0 * wall_t   # 61.0
inner_y = outer_y - 2.0 * wall_t   # 41.0

# Schraubdome
boss_centers = [(28.0, 18.0), (28.0, -18.0), (-28.0, 18.0), (-28.0, -18.0)]
boss_d = 8.0
boss_r = boss_d / 2.0
boss_top_z = 20.5
boss_start_z = floor_t - 0.5       # leicht im Boden verankert, sichtbar ab z=2.5

# Sackloecher in den Domes
pilot_d = 3.2
pilot_r = pilot_d / 2.0
pilot_depth = 10.0
pilot_bottom_z = boss_top_z - pilot_depth  # 10.5
pilot_cut_top_z = 22.5             # ueber Domtopf hinaus, schneidet nur Luft

# Lueftungsschlitze in der Vorderwand (y negativ)
vent_centers_x = [-9.0, -3.0, 3.0, 9.0]
vent_w = 2.0
vent_z0 = 8.0
vent_h = 10.0
front_outer_y = -outer_y / 2.0     # -23.0
front_inner_y = -inner_y / 2.0     # -20.5
vent_cut_y0 = front_outer_y - 1.0  # -24.0
vent_cut_y1 = front_inner_y + 0.5  # -20.0
vent_cut_y_center = (vent_cut_y0 + vent_cut_y1) / 2.0
vent_cut_y_len = vent_cut_y1 - vent_cut_y0

# Kabelausschnitt in der Rueckwand (y positiv)
cable_w = 12.0
cable_z0 = floor_t                 # 2.5
cable_h = 6.0
back_outer_y = outer_y / 2.0       # 23.0
back_inner_y = inner_y / 2.0       # 20.5
cable_cut_y0 = back_inner_y - 0.5  # 20.0
cable_cut_y1 = back_outer_y + 1.0  # 24.0
cable_cut_y_center = (cable_cut_y0 + cable_cut_y1) / 2.0
cable_cut_y_len = cable_cut_y1 - cable_cut_y0

# --- Grundkoerper ---
part = Box(outer_x, outer_y, outer_z, align=(Align.CENTER, Align.CENTER, Align.MIN))

# Innenraum ausschneiden: nach oben offen
cavity_h = outer_z + 4.0
part -= Pos(0.0, 0.0, floor_t) * Box(
    inner_x, inner_y, cavity_h, align=(Align.CENTER, Align.CENTER, Align.MIN)
)

# --- Schraubdome hinzufuegen ---
for bx, by in boss_centers:
    part += Pos(bx, by, boss_start_z) * Cylinder(
        boss_r,
        boss_top_z - boss_start_z,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
    )

# --- Sackloecher in die Domes schneiden ---
for bx, by in boss_centers:
    part -= Pos(bx, by, pilot_bottom_z) * Cylinder(
        pilot_r,
        pilot_cut_top_z - pilot_bottom_z,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
    )

# --- Lueftungsschlitze in der Vorderwand ---
for vx in vent_centers_x:
    part -= Pos(vx, vent_cut_y_center, vent_z0) * Box(
        vent_w,
        vent_cut_y_len,
        vent_h,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
    )

# --- Kabelausschnitt in der Rueckwand ---
part -= Pos(0.0, cable_cut_y_center, cable_z0) * Box(
    cable_w,
    cable_cut_y_len,
    cable_h,
    align=(Align.CENTER, Align.CENTER, Align.MIN),
)

# --- Export ---
export_stl(part, "out.stl")
