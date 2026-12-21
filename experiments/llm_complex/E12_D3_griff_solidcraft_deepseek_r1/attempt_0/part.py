import os
import math
import solidcraft as sc

# -----------------------------
# Parameters (all dimensions in mm)
# -----------------------------
BASE_RADIUS = 20.0
BASE_HEIGHT = 6.0

STEM_SPHERE_RADIUS = 7.0
STEM_SPHERE_Z = [8.0, 12.5, 17.0, 21.5, 26.0]

ARC_SPHERE_RADIUS = 5.5
ARC_CENTER_X = 0.0
ARC_CENTER_Z = 26.0
ARC_PATH_RADIUS = 12.0
ARC_ANGLE_STEP_DEG = 15.0
ARC_ANGLE_COUNT = 13

# Sphere approximation by stacked coaxial cylinders.
SLICE_HEIGHT_TARGET = 0.5
SLICE_OVERLAP = 0.05


def add_sphere_approx(d, cx, cy, cz, r):
    """Add an approximated sphere as a stack of overlapping Z-axis cylinders."""
    n_slices = max(1, int(round((2.0 * r) / SLICE_HEIGHT_TARGET)))
    h = (2.0 * r) / float(n_slices)

    for i in range(n_slices):
        # Midpoint of this slice relative to sphere center
        z_mid = cz - r + (i + 0.5) * h
        dz = z_mid - cz
        rad_sq = r * r - dz * dz
        if rad_sq <= 0.0:
            continue
        rad = math.sqrt(rad_sq)

        base_z = cz - r + i * h
        height = h

        # Extend every slice except the bottom one slightly downward so
        # adjacent slices overlap and fuse robustly.
        if i > 0:
            base_z -= SLICE_OVERLAP
            height += SLICE_OVERLAP

        d.cmd.solid.cylinder(
            radius=rad,
            height=height,
            base=[cx, cy, base_z],
            axis="Z",
            operation="join",
            targets=["Part"],
        )


with sc.session() as d:
    # 1) Base disc: radius 20, height 6, z from 0 to 6, centered at (0, 0)
    d.cmd.solid.cylinder(
        radius=BASE_RADIUS,
        height=BASE_HEIGHT,
        base=[0.0, 0.0, 0.0],
        axis="Z",
        operation="new",
        body_name="Part",
    )

    # 2) Stem: 5 overlapping spheres at x=0, y=0
    for z in STEM_SPHERE_Z:
        add_sphere_approx(d, 0.0, 0.0, z, STEM_SPHERE_RADIUS)

    # 3) Arch: 13 overlapping spheres in the XZ plane on a semicircle
    for i in range(ARC_ANGLE_COUNT):
        theta_deg = i * ARC_ANGLE_STEP_DEG
        theta = math.radians(theta_deg)
        x = ARC_CENTER_X + ARC_PATH_RADIUS * math.cos(theta)
        z = ARC_CENTER_Z + ARC_PATH_RADIUS * math.sin(theta)
        add_sphere_approx(d, x, 0.0, z, ARC_SPHERE_RADIUS)

    # Export the single connected body
    d.call("file.export", path=os.path.abspath("out.stl"), format="stl")
