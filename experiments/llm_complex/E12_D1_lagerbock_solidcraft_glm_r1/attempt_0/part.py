import os
import solidcraft as sc

# Parameters (mm)
PLATE_L = 80.0      # X
PLATE_W = 40.0      # Y
PLATE_H = 8.0       # Z
BLOCK_L = 30.0      # X
BLOCK_W = 36.0      # Y
BLOCK_H = 32.0      # Z
RIB_L = 12.0        # X
RIB_W = 8.0         # Y
RIB_H = 18.0        # Z
BORE_R = 10.0       # cross bore radius
BORE_AXIS_Z = 26.0  # cross bore axis z
MOUNT_D = 7.0       # mounting hole diameter
MOUNT_X = 28.0      # mounting hole x offset

with sc.session() as d:
    # 1) Base plate: x [-40,40], y [-20,20], z [0,8]
    d.cmd.solid.box(length=PLATE_L, width=PLATE_W, height=PLATE_H,
                    corner=[-PLATE_L / 2.0, -PLATE_W / 2.0, 0.0],
                    body_name="Part")

    # 2) Bearing block: x [-15,15], y [-18,18], z [8,40]
    d.cmd.solid.box(length=BLOCK_L, width=BLOCK_W, height=BLOCK_H,
                    corner=[-BLOCK_L / 2.0, -BLOCK_W / 2.0, PLATE_H],
                    targets=["Part"], operation="join")

    # 4) Reinforcement ribs (join before cutting the bore)
    # Right rib: x [15,27], y [-4,4], z [8,26]
    d.cmd.solid.box(length=RIB_L, width=RIB_W, height=RIB_H,
                    corner=[BLOCK_L / 2.0, -RIB_W / 2.0, PLATE_H],
                    targets=["Part"], operation="join")
    # Left rib: x [-27,-15], y [-4,4], z [8,26]
    d.cmd.solid.box(length=RIB_L, width=RIB_W, height=RIB_H,
                    corner=[-BLOCK_L / 2.0 - RIB_L, -RIB_W / 2.0, PLATE_H],
                    targets=["Part"], operation="join")

    # 3) Cross bore along Y: radius 10, axis through x=0, z=26, through block
    d.cmd.solid.cylinder(radius=BORE_R,
                         height=BLOCK_W + 2.0,
                         base=[0.0, -(BLOCK_W / 2.0 + 1.0), BORE_AXIS_Z],
                         axis="Y",
                         operation="cut",
                         targets=["Part"])

    # 5) Mounting holes through base plate: diameter 7 at (±28, 0)
    d.cmd.solid.hole(position=[MOUNT_X, 0.0, PLATE_H],
                     diameter=MOUNT_D,
                     direction=[0.0, 0.0, -1.0],
                     targets=["Part"])
    d.cmd.solid.hole(position=[-MOUNT_X, 0.0, PLATE_H],
                     diameter=MOUNT_D,
                     direction=[0.0, 0.0, -1.0],
                     targets=["Part"])

    d.call("file.export", path=os.path.abspath("out.stl"), format="stl")
