# Open-Source Bottle Opener Keychain (T3_osch_flaschenoeffner)

## Purpose
A compact, 3D-printable bottle opener designed as a keychain accessory.
The lever-style cutout on the +X side grips standard crown caps, while the
6 mm through-hole on the -X end accepts a keyring. Fully parametric and
released as Open Source Hardware.

## Dimensions
- Overall: 70 mm (X) x 32 mm (Y) x 6 mm (Z)
- Corner radius: 5 mm (all four vertical edges)
- Opener cutout: x in [19, 35], y in [-8, 8], through full thickness, open to +X
- Keyring hole: diameter 6 mm, center at (-25, 0), through hole along Z

## FDM Print Parameters (0.4 mm nozzle)
- **Material:** PETG (PLA also works; PETG recommended for durability)
- **Nozzle diameter:** 0.4 mm
- **Layer height:** 0.2 mm
- **Wall/Perimeters:** 3 (1.2 mm)
- **Infill:** 40 %, gyroid or grid
- **Top/Bottom layers:** 4 each
- **Orientation:** Flat on the print bed, Z axis up (the large 70 x 32 mm face
  on the bed). No supports required - all surfaces are vertical or horizontal,
  no overhangs steeper than 45 degrees.
- **Brim:** optional, recommended for better bed adhesion
- **Estimated print time:** ~15-20 minutes

## Build Instructions
The part is generated with CadQuery 2.8.0 (headless Python script).

1. Ensure a Python environment with CadQuery 2.8.0 installed
   (project venv: `.venv/`).
2. From the repository root, run:

   ```
   .venv/bin/python part.py
   ```

3. The script produces `out.stl` (and `out.step`) in the current directory.
4. Slice `out.stl` with your slicer of choice (e.g. PrusaSlicer, Cura)
   using the print parameters above, then print on any FDM printer.

## License
This hardware design is licensed under the
**CERN Open Hardware Licence Version 2 - Strongly Reciprocal (CERN-OHL-S-2.0)**.
See the `LICENSE` file for the SPDX identifier and details.

## Author
CAD Engineering Team - Open Source Hardware Project (T3_osch_flaschenoeffner)
