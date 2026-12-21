# Cheatsheet: SolidCraft 0.68.0 (headless Python client)

Run with project venv Python: `.venv/bin/python part.py`. Uses `solidcraft` Python package and its
downloaded `solidcraft-cli` headless engine (first run cached).
```python
import os
import solidcraft as sc
with sc.session() as d:
    d.cmd.solid.box(length=20, width=10, height=5, corner=[0,0,0], body_name="Part")
    d.cmd.solid.hole(position=[10,5,5], diameter=3)     # position on top face; through by default
    d.call("file.export", path=os.path.abspath("out.stl"), format="stl")
```
Coordinates: `box(length=X, width=Y, height=Z, corner=[x,y,z])` or `center=[x,y,z]`; default corner
at origin. `cylinder(radius=..., height=..., base=[x,y,z], axis="Z"|"X"|"Y"|[dx,dy,dz], operation=...)`:
`base` = centre of the bottom; `operation="join"` adds to `targets=["Part"]`, `"cut"` subtracts from
`targets=["Part"]`, `"new"` creates a new body. `body_name="Part"` names new bodies.
`hole(position=[x,y,z], diameter=..., depth=...|to=..., type="simple"|"counterbore"|"countersink",
cb_diameter=..., cb_depth=..., cs_diameter=..., direction=[...], targets=[...])`: `position` must lie on
a face of the body; depth is measured from that face; default goes through.
`fillet(edges=[[x,y,z], ...], radius=...)`, `chamfer(edges=[[x,y,z], ...], distance=...)`;
`combine(target="Part", tools=["Tool"], operation="join"|"cut"|"intersect")`;
`d.measure(summary=True)`, `d.changes()`. Export with `d.call("file.export", path=..., format="stl")`.
Keep one body named `"Part"`. Command discovery: `sc.find("hole")`, `help(d.cmd.solid.hole)`.
