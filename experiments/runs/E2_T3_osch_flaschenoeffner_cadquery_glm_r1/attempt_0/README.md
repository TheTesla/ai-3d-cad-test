# Open-Source Bottle Opener Keychain (T3_osch_flaschenoeffner)

## Purpose
A compact FDM-printable bottle opener that doubles as a keychain. The rectangular
slot open to the +X side acts as the opener lip; the 6 mm through-hole fits a
standard keyring. Designed as Open Source Hardware under CERN-OHL-S-2.0.

## Geometry
- Body plate: 70 mm (X) x 32 mm (Y) x 6 mm (Z), x in [-35,35], y in [-16,16], z in [0,6]
- Four vertical corners rounded with radius 5 mm
- Opener cutout: rectangular, through full thickness, open to +X side,
  x in [19,35], y in [-8,8]
- Keyring hole: diameter 6 mm, center at (x=-25, y=0), through along Z

## Print Parameters (FDM, 0.4 mm nozzle)
- Material: PLA or PETG
- Nozzle diameter: 0.4 mm
- Layer height: 0.2 mm
- Infill: 40 % (gyroid or grid)
- Perimeters (walls): 3
- Top/bottom solid layers: 4
- Orientation: flat on the print bed, z in [0,6] face down (no supports needed)
- Estimated print time: ~10-15 min

## Build Instructions
Requirements: Python 3 with CadQuery 2.8.0 (project venv).

Build the STL from the parametric script:

```bash
.venv/bin/python part.py
```

This generates `out.stl` in the current directory. Slice `out.stl` with your
slicer of choice (e.g. PrusaSlicer, Cura) using the print parameters above and
print it flat on the bed.

## License
SPDX-License-Identifier: CERN-OHL-S-2.0

This hardware design is licensed under the CERN Open Hardware Licence
Version 2 - Strongly Reciprocal (CERN-OHL-S-2.0). See the LICENSE file for
details; the full licence text is available at
https://ohwr.org/cern_ohl_s_v2.txt

## Author
CAD Engineering Team (R2) - Open Source Hardware Experiment
