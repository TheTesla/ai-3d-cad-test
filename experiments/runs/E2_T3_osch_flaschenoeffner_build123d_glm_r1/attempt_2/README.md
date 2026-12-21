# Open-Source Bottle Opener Keychain (T3_osch_flaschenoeffner)

## Purpose
A compact FDM-printable bottle opener that doubles as a keychain. The rectangular
cutout on the +X side acts as the opener lip, and a 6 mm through hole on the -X side
accepts a standard keyring.

## Dimensions
- Body plate: 70 mm (X) x 32 mm (Y) x 6 mm (Z), base at z=0
- Vertical corner fillets: radius 5 mm
- Opener cutout: x in [19, 35], y in [-8, 8], through the full thickness, open to +X
- Keyring hole: diameter 6 mm, centered at (x=-25, y=0), through along Z

## Print Parameters (FDM, 0.4 mm nozzle)
- Material: PETG (PLA also works)
- Nozzle diameter: 0.4 mm
- Layer height: 0.2 mm
- Infill: 40 % gyroid
- Perimeters (walls): 3
- Top/bottom solid layers:  winding
- Top/bottom solid layers: 4
- Orientation: flat on the print bed, z=0 face down (no supports needed)
- Brim: optional; adhesion is usually sufficient without

## Build Instructions
Requirements: Python 3.10+ with build123d 0.15.0 installed in the project venv.

1. Generate the STL:
   ```
   .venv/bin/python part.py
   ```
   This writes `out.stl` into the current working directory.
2. Slice `out.stl` with your slicer of choice (e.g. PrusaSlicer, Cura) using the
   print parameters above and print it.

## License
CERN Open Hardware Licence Version 2 - Strongly Reciprocal
SPDX-License-Identifier: CERN-OHL-S-2.0
See the LICENSE file for details.

## Author
CAD Engineering Team (R2 Proband), Open Source Hardware Experiment
