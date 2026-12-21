# Open-Source Bottle Opener Keychain (T3_osch_flaschenoeffner)

## Purpose
A compact, 3D-printable bottle opener designed as a keychain. The rectangular
cutout on the +X side acts as the opener lip for crown caps, and a 6 mm
through-hole on the -X side accepts a standard keyring. Fully parametric
Open-Source Hardware design.

## Geometry
- Body plate: 70 mm (X) x 32 mm (Y) x 6 mm (Z), x in [-35,35], y in [-16,16], z in [0,6]
- Vertical corner fillets: radius 5 mm (all four corners in XY plane)
- Bottle opener cutout: x in [19,35], y in [-8,8], through full thickness, open to +X
- Keyring hole: diameter 6 mm, center at (x=-25, y=0), through along Z

## Print Parameters (FDM, 0.4 mm nozzle)
- Material: PETG (PLA also works)
- Layer height: 0.2 mm
- Nozzle diameter: 0.4 mm
- Infill: 40 % (gyroid or grid)
- Perimeters (walls): 4
- Top/bottom solid layers: 5
- Orientation: flat on the print bed, Z axis up (as modeled, z in [0,6]); no supports needed
- Bed adhesion: brim optional

## Build Instructions
Built with SolidCraft 0.68.0 (headless Python client).

1. Install the `solidcraft` Python package and its headless engine as described
   in the SolidCraft documentation.
2. From the project root (with the project venv), run:

   ```
   .venv/bin/python part.py
   ```

3. The script writes `out.stl` in the current working directory.
4. Slice `out.stl` with your favorite slicer (e.g. PrusaSlicer, Cura) using the
   print parameters above and print it.

## License
This hardware design is licensed under the
**CERN Open Hardware Licence Version 2 - Strongly Reciprocal (CERN-OHL-S-2.0)**.
See the `LICENSE` file in this repository.

## Author
CAD Engineer (R2) - Open-Source Hardware Experiment
