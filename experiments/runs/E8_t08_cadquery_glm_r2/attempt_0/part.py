import cadquery as cq

# --- Parameters (mm) ---
plate_lx = 40.0        # plate X size
plate_ly = 30.0        # plate Y size
plate_tz = 4.0         # plate thickness (z in [0,4])

ring_axis_x = 0.0      # ring axis x position
ring_axis_z = 18.0     # ring axis z position
ring_r_out = 15.0      # ring outer radius
ring_r_in = 10.0       # ring inner radius (bore stays free)
ring_len_y = 16.0      # ring length along Y, centered at y=0
ring_embed = 1.0       # ring dips 1 mm into plate (lowest point z=3)

hole_d = 4.5           # mounting hole diameter
hole_x = 15.0          # hole x positions (+/-)
hole_y = 0.0           # hole y position

# --- Base plate: x [-20,20], y [-15,15], z [0,4] ---
plate = (
    cq.Workplane("XY")
    .box(plate_lx, plate_ly, plate_tz, centered=(True, True, False))
)

# --- Clamp ring: hollow cylinder, axis parallel to Y through (x=0, z=18) ---
# Centered at y=0, outer radius 15 -> lowest point z = 18 - 15 = 3 (1 mm overlap into plate)
ring_outer = (
    cq.Workplane("XZ")
    .workplane(offset=-ring_len_y / 2.0)   # XZ plane normal is -Y; offset -8 -> y in [-8, 8]
    .center(ring_axis_x, ring_axis_z)
    .circle(ring_r_out)
    .extrude(ring_len_y)
)
ring_inner = (
    cq.Workplane("XZ")
    .workplane(offset=-ring_len_y / 2.0 - 0.5)
    .center(ring_axis_x, ring_axis_z)
    .circle(ring_r_in)
    .extrude(ring_len_y + 1.0)
)
ring = ring_outer.cut(ring_inner)

# --- Combine plate + ring into single solid ---
part = plate.union(ring)

# --- Mounting holes: through-holes along Z, d=4.5 at (+/-15, 0) ---
part = (
    part.faces(">Z[-2]")
    .workplane()
    .pushPoints([(hole_x, hole_y), (-hole_x, hole_y)])
    .hole(hole_d)
)

# --- Export ---
result = part.val()
cq.exporters.export(result, "out.stl")
