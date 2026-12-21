import cadquery as cq

# ----------------- Parameters (mm) -----------------
plate_len_x = 40.0
plate_len_y = 30.0
plate_h = 4.0

ring_outer_r = 15.0
ring_inner_r = 10.0
ring_len_y = 16.0
ring_cx = 0.0
ring_cy = 0.0
ring_cz = 18.0   # axis parallel to Y through (x=0, z=18); lowest point z=3

hole_d = 4.5
hole_x = 15.0
hole_y = 0.0

# ----------------- Base plate -----------------
# x in [-20, 20], y in [-15, 15], z in [0, 4]
plate = cq.Solid.makeBox(
    plate_len_x,
    plate_len_y,
    plate_h,
    pnt=cq.Vector(-plate_len_x / 2.0, -plate_len_y / 2.0, 0.0),
)

# ----------------- Clamp ring -----------------
# Hollow cylinder, axis parallel to Y, y in [-8, 8], centered at (x=0, z=18)
y_start = ring_cy - ring_len_y / 2.0
ring_outer = cq.Solid.makeCylinder(
    ring_outer_r,
    ring_len_y,
    pnt=cq.Vector(ring_cx, y_start, ring_cz),
    dir=cq.Vector(0.0, 1.0, 0.0),
)
ring_inner = cq.Solid.makeCylinder(
    ring_inner_r,
    ring_len_y,
    pnt=cq.Vector(ring_cx, y_start, ring_cz),
    dir=cq.Vector(0.0, 1.0, 0.0),
)
ring = ring_outer.cut(ring_inner)

# ----------------- Fuse plate + ring into one body -----------------
# Ring bottom is at z = 3 < plate top z = 4 -> 1 mm overlap, solid connection.
body = plate.fuse(ring)

# ----------------- Mounting holes (through Z) -----------------
for sx in (1.0, -1.0):
    drill = cq.Solid.makeCylinder(
        hole_d / 2.0,
        plate_h + 2.0,
        pnt=cq.Vector(sx * hole_x, hole_y, -1.0),
        dir=cq.Vector(0.0, 0.0, 1.0),
    )
    body = body.cut(drill)

# ----------------- Export single closed solid -----------------
solids = body.Solids()
assert len(solids) == 1, f"Expected 1 solid, got {len(solids)}"
result = solids[0]

cq.exporters.export(result, "out.stl")
