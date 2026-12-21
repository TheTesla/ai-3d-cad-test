# Cheatsheet: FreeCAD 1.1.3 headless (`freecadcmd`)

Run: `freecadcmd part.py` (conda env `tools/conda-cad/bin/freecadcmd`, `QT_QPA_PLATFORM=offscreen`).
Script must export `out.stl`: `shape.exportStl("out.stl")`. Units mm. No GUI, no `Gui` module.
Import: `import FreeCAD as App; import Part`.
Primitives: `Part.makeBox(length, width, height, App.Vector(x,y,z))` (corner at vector!);
`Part.makeCylinder(radius, height, App.Vector(x,y,z), App.Vector(0,0,1))` (base centre at vector, direction);
`Part.makeSphere(r, pnt)`, `Part.makeTorus(...)`.
Booleans: `a.fuse(b)`, `a.cut(b)`, `a.common(b)`. Transforms: `shape.translate(App.Vector(...))`,
`shape.rotate(App.Vector(0,0,0), App.Vector(0,1,0), 90)`. Optional cleanup: `shape.removeSplitter()`.
Check `shape.isValid()`, `shape.Volume`. For multiple solids use `Part.makeCompound([...])` only if needed;
prefer a single fused solid. `.fuse()` can leave coplanar seams; `.removeSplitter()` helps.
Export via `shape.exportStl("out.stl")`; for finer mesh use
`shape.exportStl("out.stl", 0.05)`? (optional tolerance) — default is fine.

Verified minimal example:
```python
import FreeCAD as App
import Part
box = Part.makeBox(20, 10, 5)
cyl = Part.makeCylinder(1.5, 5, App.Vector(10, 5, 0), App.Vector(0, 0, 1))
shape = box.cut(cyl)
print("valid", shape.isValid(), "vol", shape.Volume)
shape.exportStl("out.stl")
```
