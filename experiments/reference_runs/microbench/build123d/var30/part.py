from build123d import *
L = 30
with BuildPart() as p:
    Box(L, 10, 5, align=(Align.MIN, Align.CENTER, Align.MIN))
    with Locations((L/2, 0, 5)):
        Cylinder(1.5, 5, align=(Align.CENTER, Align.CENTER, Align.MAX), mode=Mode.SUBTRACT)
export_stl(p.part, "out.stl")
