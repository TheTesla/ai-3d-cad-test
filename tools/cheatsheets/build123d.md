# Cheatsheet: build123d 0.15.0 (headless Python)

Run with project venv Python: `.venv/bin/python part.py`. Script must export `out.stl` via
`export_stl(part.part, "out.stl")` (or `export_stl(obj, "out.stl")`). Units mm.
Two styles: builder API (`with BuildPart() as p:`) and algebra API (`Box(...) - Cylinder(...)`).
Builder: `Box(l,w,h, align=(Align.CENTER, Align.CENTER, Align.MIN))` puts base on z=0;
`Cylinder(radius, height, align=..., mode=Mode.SUBTRACT)`; `with Locations((x,y,z)):`; `with
BuildSketch() as s: Rectangle(w,h)` + `extrude(amount=...)`; `fillet(edges, radius)`;
`chamfer(edges, length)`; `Hole(radius)`; `Mode.ADD/SUBTRACT/INTERSECT`.
Algebra: `part = Box(20,10,5, align=(Align.CENTER,Align.CENTER,Align.MIN)) - Pos(10,5,0)*Cylinder(1.5,5)`.
Export: `export_stl(part, "out.stl")`. Avoid multiple disjoint solids unless intended.

Verified minimal example:
```python
from build123d import *
with BuildPart() as p:
    Box(20, 10, 5, align=(Align.CENTER, Align.CENTER, Align.MIN))
    with Locations((0, 0, 5)):
        Cylinder(1.5, 5, align=(Align.CENTER, Align.CENTER, Align.MAX), mode=Mode.SUBTRACT)
export_stl(p.part, "out.stl")
```
