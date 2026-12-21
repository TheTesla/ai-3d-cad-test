# Bottle Opener Keychain (T3_osch_flaschenoeffner)

## Purpose
A compact, 3D-printable bottle opener designed as a keychain accessory.
The rectangular opener notch is open to the +X side and grips standard
crown caps; the 6 mm through-hole fits a keyring. Fully parametric
Open-Source Hardware (CERN-OHL-S-2.0).

## Geometry
- Body plate: 70 mm (X) x 32 mm (Y) x 6 mm (Z), x in [-35,35], y in [-16,16], z in [0,6]
- Four vertical corners rounded with radius 5 mm
- Opener cutout: x in [19,35], y in [-8,8], through the full thickness, open to +X
- Keyring hole: diameter 6 mm, centre at (x=-25, y=0), through along Z

## Print Parameters (FDM, 0.4 mm nozzle)
- Material: PLA or PETG
- Nozzle: 0.4 mm
- Layer height: 0.2 mm
- Infill: 40 % (gyroid or grid)
- Perimeters (walls): 3
- Top/bottom solid layers: 4
- Orientation: flat on the print bed, Z up (as modelled, z in [0,6]); no supports needed
- Estimated print time: ~15-20 min

## Build (reproduce the STL from source)
Tool: FreeCAD 1.1.3 (headless, `freecadcmd`)

```bash
# from the directory containing part.py
QT_QPA_PLATFORM=offscreen freecadcmd part.py
```

This generates `out.stl` in the current working directory. Slice `out.stl`
with your favourite slicer (PrusaSlicer, Cura, etc.) and print flat.

## License
CERN Open Hardware Licence Version 2 - Strongly Reciprocal
SPDX-License-Identifier: CERN-OHL-S-2.0
See the LICENSE file in this repository.

## Author
CAD Engineer (R2) - Open-Source-Hardware experiment contribution, 2025.
