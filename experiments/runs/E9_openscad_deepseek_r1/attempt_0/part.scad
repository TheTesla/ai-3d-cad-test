// =============================================================
//  DeskMate - Desk Phone Stand with Pen Tray and Cable Channel
//  OpenSCAD 2021.01 | units: mm | print Z-up, no supports
//  Licence: CERN-OHL-S-2.0
// =============================================================

/* ---------- resolution ---------- */
$fn = 64;

/* ---------- overall envelope (X, Y, Z) ---------- */
W        = 150;    // total width
D        =  90;    // total depth
H        =  85;    // total height
base_h   =   9;    // base plate thickness
corner_r =  12;    // outer vertical corner radius

/* ---------- front tray + phone lip ---------- */
tray_depth =  38;  // Y size of the front block (0 .. tray_depth)
tray_h     =  11;  // wall height above the base
tray_wall  =   3;  // tray wall thickness
lip_t      =  12;  // phone lip / tray back wall thickness
tray_r     =   9;  // pocket corner radius (= corner_r - tray_wall)
pocket_d   = tray_depth - tray_wall - lip_t;   // 23 mm pocket depth

/* ---------- phone cradle ---------- */
stand_front_y = 50;   // Y where the inclined ramp meets the base top
stand_tilt    = 20;   // lean angle from vertical [deg]
shell_t       =  3.5; // wall thickness of the hollow stand

/* ---------- charging cable channel ---------- */
cable_w     = 22;     // width (X) of the notch
cable_y0    = 25;     // channel start (towards the tray)
cable_y1    = 42;     // channel end   (under the phone)
cable_depth =  3;     // groove depth into the base top

/* ---------- derived values ---------- */
function ramp_y(z) = stand_front_y + (z - base_h) * tan(stand_tilt);

inner_off    = shell_t / cos(stand_tilt);      // horizontal offset of inner ramp wall
cavity_z0    = base_h + shell_t;               // cavity floor
cavity_y0    = ramp_y(cavity_z0) + inner_off;
cavity_z_top = H + 2;                          // cut through the top
cavity_y_top = ramp_y(cavity_z_top) + inner_off;
cavity_yb    = D - shell_t + 1;                // trimmed by the inset footprint

/* ---------- helpers ---------- */
module rounded_rect_2d(w, d, r) {
    hull() {
        for (x = [r, w - r], y = [r, d - r])
            translate([x, y]) circle(r = r);
    }
}

module prism_yz(pts) {
    // polygon given in (Y,Z) coordinates, extruded along +X
    translate([-1, 0, 0])
    rotate([0, 0, 90]) rotate([90, 0, 0])
    linear_extrude(height = W + 2)
    polygon(points = pts);
}

/* ---------- outer body ---------- */
module outer_body() {
    // base plate (slightly oversized, trimmed by the footprint)
    translate([-1, -1, 0]) cube([W + 2, D + 2, base_h]);
    // front block: tray walls + phone lip
    translate([-1, -1, base_h - 1]) cube([W + 2, tray_depth + 1, tray_h + 1]);
    // phone support wedge
    prism_yz([
        [ramp_y(base_h - 1), base_h - 1],
        [ramp_y(base_h),     base_h],
        [ramp_y(H),          H],
        [D + 1,              H],
        [D + 1,              base_h - 1]
    ]);
}

/* ---------- hollow interior of the phone stand (open at the top) ---------- */
module stand_cavity() {
    intersection() {
        prism_yz([
            [cavity_y0,    cavity_z0],
            [cavity_y_top, cavity_z_top],
            [cavity_yb,    cavity_z_top],
            [cavity_yb,    cavity_z0]
        ]);
        translate([shell_t, shell_t, 0])
            linear_extrude(height = H + 10)
            rounded_rect_2d(W - 2*shell_t, D - 2*shell_t, corner_r - shell_t);
    }
}

/* ---------- final part ---------- */
difference() {
    // outer shape trimmed to one constant rounded footprint
    intersection() {
        outer_body();
        linear_extrude(height = H + 2) rounded_rect_2d(W, D, corner_r);
    }

    // tray pocket (floor = base top, 3 mm walls)
    translate([tray_wall, tray_wall, base_h])
        linear_extrude(height = tray_h + 2)
        rounded_rect_2d(W - 2*tray_wall, pocket_d, tray_r);

    // charging cable channel through lip and base
    translate([W/2 - cable_w/2, cable_y0, base_h - cable_depth])
        cube([cable_w, cable_y1 - cable_y0, tray_h + cable_depth + 4]);

    // hollow stand shell
    stand_cavity();
}
