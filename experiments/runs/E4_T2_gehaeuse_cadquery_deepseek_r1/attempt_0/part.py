import cadquery as cq

# --- Parameter (mm) ---
L = 66.0                 # Außenlänge X
W = 46.0                 # Außenbreite Y
H = 26.0                 # Außenhöhe Z
t_w = 2.5                # Wandstärke
t_b = 2.5                # Bodenstärke

inner_L = L - 2.0 * t_w  # 61.0
inner_W = W - 2.0 * t_w  # 41.0

boss_d = 8.0             # Dom-Außendurchmesser
boss_r = boss_d / 2.0
boss_z0 = 2.0            # in Boden eingebettet (sichtbar erst ab z=2.5)
boss_top = 20.5          # Domoberkante
boss_h = boss_top - boss_z0
boss_centers = [(28.0, 18.0), (-28.0, 18.0), (28.0, -18.0), (-28.0, -18.0)]

pilot_d = 3.2            # Sacklochdurchmesser
pilot_bottom = 10.5      # Sacklochboden
pilot_cut_top = 30.0     # Schneidzylinder bis oberhalb Dom
pilot_r = pilot_d / 2.0
pilot_h = pilot_cut_top - pilot_bottom

slot_w = 2.0             # Schlitzbreite X
slot_z0 = 8.0
slot_z1 = 18.0
slot_h = slot_z1 - slot_z0
slot_centers_x = [-9.0, -3.0, 3.0, 9.0]
slot_y0 = -24.0          # vor Außenwand
slot_y1 = -19.0          # bis in den Innenraum (dort leer)
slot_depth = slot_y1 - slot_y0

cable_x0 = -6.0
cable_x1 = 6.0
cable_width = cable_x1 - cable_x0
cable_z0 = 2.5
cable_z1 = 8.5
cable_h = cable_z1 - cable_z0
cable_y0 = 19.0          # Innenraumseite
cable_y1 = 24.0          # außerhalb Rückwand
cable_depth = cable_y1 - cable_y0

# --- 1) Außenquader ---
result = cq.Solid.makeBox(
    L, W, H,
    pnt=cq.Vector(-L / 2.0, -W / 2.0, 0.0)
)

# --- 2) Innenraum ausräumen (nach +Z offen) ---
cavity_h = H - t_b + 5.0  # bis über die Oberkante
cavity = cq.Solid.makeBox(
    inner_L, inner_W, cavity_h,
    pnt=cq.Vector(-inner_L / 2.0, -inner_W / 2.0, t_b)
)
result = result.cut(cavity)

# --- 3) Schraubdome fusionieren ---
for cx, cy in boss_centers:
    boss = cq.Solid.makeCylinder(
        boss_r, boss_h,
        pnt=cq.Vector(cx, cy, boss_z0),
        dir=cq.Vector(0.0, 0.0, 1.0)
    )
    result = result.fuse(boss)

# --- 4) Sacklöcher (Pilotbohrungen) schneiden ---
for cx, cy in boss_centers:
    pilot = cq.Solid.makeCylinder(
        pilot_r, pilot_h,
        pnt=cq.Vector(cx, cy, pilot_bottom),
        dir=cq.Vector(0.0, 0.0, 1.0)
    )
    result = result.cut(pilot)

# --- 5) Vier vertikale Lüftungsschlitze in der Vorderwand ---
for sx in slot_centers_x:
    slot = cq.Solid.makeBox(
        slot_w, slot_depth, slot_h,
        pnt=cq.Vector(sx - slot_w / 2.0, slot_y0, slot_z0)
    )
    result = result.cut(slot)

# --- 6) Kabelausschnitt in der Rückwand ---
cable = cq.Solid.makeBox(
    cable_width, cable_depth, cable_h,
    pnt=cq.Vector(cable_x0, cable_y0, cable_z0)
)
result = result.cut(cable)

# --- Export ---
cq.exporters.export(result, "out.stl")
