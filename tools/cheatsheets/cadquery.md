# Cheatsheet: CadQuery 2.8.0 (headless Python)

Run with project venv Python: `.venv/bin/python part.py`. Script must export `out.stl` via
`cq.exporters.export(result, "out.stl")` (or `result.exportStl("out.stl")`).
Units mm. Fluent `Workplane` API. `Workplane("XY")` has XY plane, +Z normal.
`box(length, width, height, centered=(True,True,True))`; use `centered=(True,True,False)` to sit on z=0.
`workplane(offset=...)`, `.center(x,y)`, `.rect(w,h)`, `.circle(r)`, `.polygon(...)`, `.extrude(h)`,
`.cutBlind(-d)` / `.cutThruAll()`, `.hole(d)`, `.pushPoints([(x,y),...]).hole(d)`, `.fillet(radius)`,
`.edges("|Z").fillet(r)`, `.faces(">Z").workplane().hole(d)`.
3D primitives: `cq.Solid.makeBox(l,w,h, pnt=cq.Vector(...))`, `cq.Solid.makeCylinder(radius, height, pnt=..., dir=...)`.
Booleans: `a.fuse(b)`, `a.cut(b)`, `a.intersect(b)`, or `cq.Compound.makeCompound([...])` (avoid separate
bodies). Always keep a single solid; `.val()` for the shape.

Verified minimal example:
```python
import cadquery as cq
res = cq.Workplane("XY").box(20, 10, 5, centered=(True, True, False))
res = res.faces(">Z").workplane().hole(3)      # through-hole d=3 at center
cq.exporters.export(res, "out.stl")
```
