import os
import solidcraft as sc

# ---- Parameters (mm) ----
base_x = 80.0
base_y = 40.0
base_z = 8.0
base_corner = [-base_x / 2.0, -base_y / 2.0, 0.0]

block_x = 30.0
block_y = 36.0
block_z = 32.0
block_corner = [-block_x / 2.0, -block_y / 2.0, base_z]

rib_x = 12.0
rib_y = 8.0
rib_z = 18.0
rib_right_corner = [block_x / 2.0, -rib_y / 2.0, base_z]
rib_left_corner = [-block_x / 2.0 - rib_x, -rib_y / 2.0, base_z]

bore_radius = 10.0
bore_z = 26.0
bore_y_min = -19.0
bore_y_max = 19.0
bore_length = bore_y_max - bore_y_min

mount_diameter = 7.0
mount_radius = mount_diameter / 2.0
mount_x = 28.0
mount_y = 0.0
mount_height = base_z

with sc.session() as d:
    # Grundplatte
    d.cmd.solid.box(
        length=base_x,
        width=base_y,
        height=base_z,
        corner=base_corner,
        body_name="Part",
    )

    # Lagerblock
    d.cmd.solid.box(
        length=block_x,
        width=block_y,
        height=block_z,
        corner=block_corner,
        body_name="Block",
    )

    # Verstärkungsrippen
    d.cmd.solid.box(
        length=rib_x,
        width=rib_y,
        height=rib_z,
        corner=rib_right_corner,
        body_name="RibRight",
    )
    d.cmd.solid.box(
        length=rib_x,
        width=rib_y,
        height=rib_z,
        corner=rib_left_corner,
        body_name="RibLeft",
    )

    # Alles zu einem Körper verbinden
    d.cmd.solid.combine(
        target="Part",
        tools=["Block", "RibRight", "RibLeft"],
        operation="join",
    )

    # Querbohrung entlang Y durch den Lagerblock
    d.cmd.solid.cylinder(
        radius=bore_radius,
        height=bore_length,
        base=[0.0, bore_y_min, bore_z],
        axis="Y",
        operation="cut",
        targets=["Part"],
    )

    # Zwei Montagebohrungen durch die Grundplatte
    d.cmd.solid.cylinder(
        radius=mount_radius,
        height=mount_height,
        base=[mount_x, mount_y, 0.0],
        axis="Z",
        operation="cut",
        targets=["Part"],
    )
    d.cmd.solid.cylinder(
        radius=mount_radius,
        height=mount_height,
        base=[-mount_x, mount_y, 0.0],
        axis="Z",
        operation="cut",
        targets=["Part"],
    )

    d.call("file.export", path=os.path.abspath("out.stl"), format="stl")
