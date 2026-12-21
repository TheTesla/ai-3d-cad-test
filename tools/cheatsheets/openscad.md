# Cheatsheet: OpenSCAD 2021.01 (headless)

Run: `openscad -o out.stl part.scad` (harness uses the extracted AppImage `tools/squashfs-root/AppRun`).
Script must write `out.stl` in the current working directory (the `-o` flag does this).
Units: mm. Set `$fn` (e.g. 64) for round features; default is low-poly.
Modifier `$fn` can be global; `cube([x,y,z], center=true/false)`; `cylinder(h, r|d, center=false)`;
`translate([x,y,z])`, `rotate([rx,ry,rz])`, `mirror([1,0,0])`, booleans `union(){...}`, `difference(){...}`,
`intersection(){...}`. `linear_extrude(height)` for 2D `square`/`circle`/`polygon`; `rotate_extrude()`.
`hull(){...}` for fillets/connections. `minkowski()` is slow — avoid. Keep variables at top for parametricity.

Verified minimal example (20x10x5 box with d=3 through-hole):
```openscad
$fn = 64;
difference() {
    cube([20, 10, 5]);                      // corner at origin
    translate([10, 5, -1]) cylinder(h = 7, d = 3);
}
```
Output STL; check watertight via trimesh.
