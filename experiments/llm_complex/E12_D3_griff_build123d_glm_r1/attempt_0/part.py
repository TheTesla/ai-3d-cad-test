from build123d import *
import math

# Parameters (mm)
BASE_RADIUS = 20.0
BASE_HEIGHT = 6.0
STEM_BALL_RADIUS = 7.0
STEM_Z = [8.0, 12.5, 17.0, 21.5, 26.0]
ARC_BALL_RADIUS = 5.5
ARC_CENTER_X = 0.0
ARC_CENTER_Z = 26.0
ARC_RADIUS = 12.0
ARC_COUNT = 13
ARC_ANGLE_STEP = 15.0  # degrees

# Build the part
with BuildPart() as p:
    # Base disc: cylinder radius 20, height 6, z from 0 to 6
    Cylinder(
        BASE_RADIUS,
        BASE_HEIGHT,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
    )

    # Stem: chain of 5 overlapping spheres
    for z in STEM_Z:
        with Locations((0.0, 0.0, z)):
            Sphere(STEM_BALL_RADIUS)

    # Arc: chain of 13 overlapping spheres in XZ plane (y=0)
    # Half circle around (0, 26) radius 12, theta = 0..180 deg
    for i in range(ARC_COUNT):
        theta = math.radians(i * ARC_ANGLE_STEP)
        x = ARC_CENTER_X + ARC_RADIUS * math.cos(theta)
        z = ARC_CENTER_Z + ARC_RADIUS * math.sin(theta)
        with Locations((x, 0.0, z)):
            Sphere(ARC_BALL_RADIUS)

export_stl(p.part, "out.stl")
