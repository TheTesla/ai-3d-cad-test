# Cheatsheet: xyzcadrs + fuzzyometry 0.0.11 (smooth SDF primitives)

Run with project venv Python: `.venv/bin/python part.py`; render with `xyzcadrs.render_and_save(field, "out.stl", res_mm)`.
`fuzzyometry` provides numba-jitted signed-distance fields (SDF: **negative inside**, positive outside)
and smooth combinations. Import submodules explicitly:
```python
from numba import njit
from xyzcadrs import render_and_save
from fuzzyometry import bodies as fzb
from fuzzyometry import combinations as cmb
```
Bodies (centered at origin unless offset manually):
- `fzb.fz_cuboid((x,y,z), (sx,sy,sz), r=0.0)` — box with dimensions sx,sy,sz (full sizes), optional corner radius r.
- `fzb.fz_sphere((x-cx,y-cy,z-cz), r)`
- `fzb.fz_circle((x-cx,y-cy), r)` — 2D circle SDF (combine with z slab for cylinders: `max(fz_circle(...), abs(z-cz)-h/2)`)
Combination helpers (semantics: SDF negative inside; result negative = solid):
- `cmb.fz_and_chamfer(r, a, b, ...)` — smooth **AND / intersection** (also used for subtraction:
  `fz_and_chamfer(0.2, body, -hole)` removes the hole, because `-hole` is positive inside the hole).
  **r must be > 0** (e.g. 0.1–0.5).
- `cmb.fz_or_chamfer(r, a, b, ...)` — smooth **OR / union** of solids (solid if any input is inside).
- For exact booleans without blend use `min(a, b)` for union, `max(a, b)` for intersection,
  `max(body, -hole)` for subtraction. (SDF convention: negative inside, so union = min, intersection = max.)
Pitfall: with `r=0.0` in `fz_and_chamfer`/`fz_or_chamfer` deep interior returns exactly 0 and is rendered as air; always use a small positive r.
Pitfall: field must return an integer material id (1 solid, 0 air): `return 1 if sdf < 0 else 0`.
Add a bounding-box guard. Resolution 0.4–0.6 mm prototype; expect larger STLs than B-Rep.
Verified pattern (box 20x10x5 with d=3 hole):
```python
from numba import njit
from xyzcadrs import render_and_save
from fuzzyometry import bodies as fzb, combinations as cmb

@njit
def field(p):
    x, y, z, params = p
    if max(abs(x), abs(y), abs(z)) > 30:
        return 0
    box = fzb.fz_cuboid((x, y, z - 2.5), (20.0, 10.0, 5.0), 0.0)
    cyl = max((x*x + y*y)**0.5 - 1.5, abs(z - 2.5) - 2.5)
    s = cmb.fz_and_chamfer(0.15, box, -cyl)
    return 1 if s < 0 else 0

render_and_save(field, "out.stl", 0.5)
```
