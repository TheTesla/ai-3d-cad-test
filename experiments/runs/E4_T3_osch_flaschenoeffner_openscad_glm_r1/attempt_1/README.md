# T3_osch_flaschenoeffner — Bottle Opener Keychain

## Purpose
A flat, 3D-printable bottle opener keychain. The rectangular notch on the +X side
grips a crown cap, the through-hole on the -X side accepts a standard keyring.
Designed as Open Source Hardware (CERN-OHL-S-2.0).

## Geometry
- Body plate: 70 x 32 x 6 mm (x in [-35,35], y in [-16,16], z in [0,6])
- Vertical corner radius: 5 mm (all four corners)
- Opener notch: x in [19,35], y in [-8,8], through full thickness, open to +X
- Keyring hole: diameter 6 mm, center at (-25, 0), through hole along Z

## Print Parameters (FDM, 0.4 mm nozzle)
- Material: PLA or PETG
- Nozzle: 0.4 mm
- Layer height: 0.2 mm
- Infill: 40 % (gyroid or grid)
- Perimeters/walls: 3
- Top/bottom solid layers: 4
- Orientation: flat on the build plate, z = 0 face down (no supports needed;
  all walls vertical, no overhangs > 45 degrees)
- No supports, no brim required; optional 5 mm brim for small-bed adhesion
- Note: if the keyring fits too tightly, apply a 0.2 mm hole compensation
  (horizontal expansion) in the slicer.

## Build Instructions
Tool: OpenSCAD 2021.01 (headless)

Command:
```
openscad -o out.stl part.scad
```
This produces `out.stl` in the current working directory. Slice the STL with your
slicer of choice (e.g. PrusaSlicer, Cura) using the parameters above.

## License
SPDX-License-Identifier: CERN-OHL-S-2.0
This project is licensed under the CERN Open Hardware Licence Version 2 - Strongly
Reciprocal (CERN-OHL-S-2.0). See the LICENSE file for details; the full licence text
is available at https://ohwr.org/cern_ohl_s_v2.txt.

## Author
CAD Engineer (Proband R2), controlled CAD experiment.
