// T3_osch_flaschenoeffner - Open-Source bottle opener keychain
// SPDX-License-Identifier: CERN-OHL-S-2.0
// Units: mm, Z up. Plate: x in [-35,35], y in [-16,16], z in [0,6].

$fn = 64;

// ---------- Parameters ----------
L        = 70;   // plate length X
W        = 32;   // plate width Y
H        = 6;    // plate thickness Z
r_corner = 5;    // vertical corner radius (XY)
notch_x0 = 19;   // opener notch start X
notch_y  = 16;   // opener notch width (y in [-8,8])
hole_d   = 6;    // keyring hole diameter
hole_cx  = -25;  // keyring hole center X
hole_cy  = 0;    // keyring hole center Y

// ---------- Base plate: rounded rectangle extruded in Z ----------
// 2D profile: square with rounded corners via offset shrink + grow (as operations)
module rounded_plate() {
    linear_extrude(height = H)
        offset(r = r_corner)
            offset(delta = -r_corner)
                square([L, W], center = true);
}

difference() {
    rounded_plate();

    // ---------- Opener notch: through cut, open to +X ----------
    // extend past x=35 to avoid coplanar face
    translate([notch_x0, -notch_y/2, -1])
        cube([L - notch_x0 + 2, notch_y, H + 2]);

    // ---------- Keyring hole: through hole along Z ----------
    translate([hole_cx, hole_cy, -1])
        cylinder(h = H + 2, d = hole_d, center = false);
}
