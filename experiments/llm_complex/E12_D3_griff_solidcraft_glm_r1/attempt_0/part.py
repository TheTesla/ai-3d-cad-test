import os
import math
import solidcraft as sc

# Parameters (mm)
BASE_RADIUS = 20.0
BASE_HEIGHT = 6.0
STEM_RADIUS = 7.0
STEM_Z = [8.0, 12.5, 17.0, 21.5, 26.0]
ARC_RADIUS_BALL = 5.5
ARC_CENTER_X = 0.0
ARC_CENTER_Z = 26.0
ARC_RADIUS = 12.0
ARC_COUNT = 13
ARC_STEP = 15.0  # degrees, theta = 0..180

with sc.session() as d:
    # Base disc: cylinder radius 20, height 6, z from 0 to 6, centered at (0,0)
    d.cmd.solid.cylinder(
        radius=BASE_RADIUS,
        height=BASE_HEIGHT,
        base=[0.0, 0.0, 0.0],
        axis="Z",
        operation="new",
        body_name="Part",
    )

    # Stem: chain of 5 overlapping spheres, radius 7, at x=0, y=0
    for z in STEM_Z:
        d.cmd.solid.sphere(
            radius=STEM_RADIUS,
            center=[0.0, 0.0, z],
            operation="join",
            targets=["Part"],
        )

    # Arc: chain of 13 overlapping spheres, radius 5.5, in XZ plane (y=0),
    # on a semicircle around (x=0, z=26) with radius 12
    for i in range(ARC_COUNT):
        theta = math.radians(i * ARC_STEP)
        x = ARC_CENTER_X + ARC_RADIUS * math.cos(theta)
        z = ARC_CENTER_Z + ARC_RADIUS * math.sin(theta)
        d.cmd.solid.sphere(
            radius=ARC_RADIUS_BALL,
            center=[x, 0.0, z],
            operation="join",
            targets=["Part"],
        )

    # Export STL
    d.call("file.export", path=os.path.abspath("out.stl"), format="stl")
