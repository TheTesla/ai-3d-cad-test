// Open-Source-Flaschenöffner-Schlüsselanhänger
// SPDX-License-Identifier: CERN-OHL-S-2.0
// Author: CAD Engineer (R2)
// Units: mm, Z up. Body: x in [-35,35], y in [-16,16], z in [0,6].

$fn = 64;

// ---------- Parameters ----------
body_len_x   = 70;   // X extent
body_wid_y   = 32;   // Y extent
body_h_z     = 6;    // Z extent (thickness)
corner_r     = 5;    // corner fillet radius in XY plane

opener_x0    = 19;   // opener cutout: x in [19,35]
opener_x1    = 35;
opener_y0    = -8;   // opener cutout: y in [-8,8]
opener_y1    = 8;

ring_d       = 6;    // keyring hole diameter
ring_cx      = -25;  // keyring hole center x
ring_cy      = 0;    // keyring hole center y

// ---------- Derived ----------
eps = 0.5; // safety margin for boolean cuts

// Rounded-rectangle plate: x in [-35,35], y in [-16,16], z in [0,6]
// Built via hull of four corner cylinders (quarter-circle rounded corners).
module rounded_plate() {
    hull() {
        for (sx = [-1, 1], sy = [-1, 1]) {
            translate([sx * (body_len_x/2 - corner_r),
                       sy * (body_wid_y/2 - corner_r), 0])
                cylinder(h = body_h_z, r = corner_r);
        }
    }
}

// Opener cutout: rectangular slot through full thickness, open to +X side.
// x in [19,35], y in [-8,8]. Extended beyond x=35 to guarantee a clean open cut.
module opener_cutout() {
    translate([opener_x0, opener_y0, -eps])
        cube([opener_x1 - opener_x0 + eps, opener_y1 - opener_y0, body_h_z + 2*eps]);
}

// Keyring through-hole along Z, d=6, center (-25, 0).
module ring_hole() {
    translate([ring_cx, ring_cy, -eps])
        cylinder(h = body_h_z + 2*eps, d = ring_d);
}

// ---------- Model ----------
difference() {
    rounded_plate();
    opener_cutout();
    ring_hole();
}
