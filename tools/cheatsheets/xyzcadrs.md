# Cheatsheet: xyzcadrs 0.4.1 (implicit field, Rust renderer)

Run with project venv Python: `.venv/bin/python part.py`. Script must call
`render_and_save(field, "out.stl", res_mm)` and produce `out.stl`.
The field is a numba `@njit` function taking ONE tuple argument `p = (x, y, z, params)` and returning
a material id: `1` (or True) inside solid, `0` outside. Units mm. Coordinates are centered at origin;
translate/offset primitives yourself. Start with a bounding-box guard for speed.
Primitive patterns (analytic, numba-compatible; no Python lists/strings):
- Box centered at (cx,cy,cz) with half-sizes (hx,hy,hz): `inside = abs(x-cx)<hx and abs(y-cy)<hy and abs(z-cz)<hz`
- Sphere: `(x-cx)**2+(y-cy)**2+(z-cz)**2 < r*r`
- Cylinder along Z at (cx,cy), z in [z0,z1]: `(x-cx)**2+(y-cy)**2 < r*r and z0 < z < z1`
- Cylinder along Y: use x,z radial condition and y range.
- Boolean union: `a or b`; difference: `a and not b`; intersection: `a and b`.
Resolution `res_mm`: 0.4–0.6 for prototypes (finer = slower, bigger STL).
```python
from numba import njit
from xyzcadrs import render_and_save

@njit
def field(p):
    x, y, z, params = p
    if abs(x) > 30 or abs(y) > 30 or abs(z) > 30:
        return 0
    box = abs(x) < 10 and abs(y) < 5 and 0 <= z < 5
    hole = (x*x + y*y) < 1.5*1.5
    return 1 if (box and not hole) else 0

render_and_save(field, "out.stl", 0.5)
```
Avoid smooth blends not expressible with comparisons; fuzzyometry offers SDF helpers (see its cheatsheet).
