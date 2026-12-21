# Desk Cable Saddle with Snap Clip

An open-source hardware desk cable organizer that clamps onto the edge of a desk
without tools or adhesives. The U-shaped saddle holds 2-3 cables (up to ~18 mm
total bundle width) and the L-shaped clip hooks over a desk edge up to 22 mm
thick. A finger tab on the clip makes removal easy.

## Purpose
Keep charging cables, USB cables and headphone cables within reach at the front
edge of a desk, preventing them from falling behind the desk when unplugged.

## Function
- U-shaped channel (18 mm inner width, 8 mm deep) cradles the cable bundle.
- L-shaped clip hooks under the desk edge; the vertical wall rests against the
  desk side. No screws, no glue.
- Finger tab on the back of the clip for quick attachment/removal.
- All outer vertical edges are filleted (2 mm) for comfort and printability.

## Print Parameters (FDM, 0.4 mm nozzle)
- Material: PLA or PETG
- Layer height: 0.2 mm
- Perimeters (walls): 3
- Infill: 40 % gyroid
- Supports: **none required** (all overhangs are printable; the clip arm
  prints as a bridge over the desk gap)
- Orientation: print as modeled, saddle channel opening up
- Estimated print time: ~25 min

## Build Instructions
1. Clone or download this repository.
2. Create/activate the project virtualenv with CadQuery 2.8.0 installed.
3. From the project root run:

   ```
   .venv/bin/python part.py
   ```

4. The script writes `out.stl` in the current directory.
5. Slice `out.stl` with your preferred slicer and print.

## Parametric Adjustment
All dimensions are named parameters at the top of `part.py`. To fit a thicker
desk edge, increase `clip_gap`; to hold a larger cable bundle, increase
`channel_inner_w`.

## Author
CAD Engineer (R2) — Sentinel OSH experiment.

## License
CERN Open Hardware Licence Version 2 - Strongly Reciprocal (CERN-OHL-S-2.0).
