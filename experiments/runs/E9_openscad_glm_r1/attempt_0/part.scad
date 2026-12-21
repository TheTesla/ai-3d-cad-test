// ============================================================
// Desk Cable Dock "TriDock" — Open Source Hardware (CERN-OHL-S-2.0)
// A weighted desk-edge cable dock with three slots for USB-C /
// Lightning / Micro-USB cables, printed without supports.
//
// Coordinate system: base plate lies in XY plane, Z up.
// Origin at front-left-bottom corner of the base plate.
//
// Author: CAD Engineer (R2)
// License: CERN-OHL-S-2.0
// ============================================================

// ---------------- Parameters (mm) ----------------
$fn = 64;

// Base plate
base_len      = 90;    // X extent
base_wid      = 40;    // Y extent
base_thk      = 6;     // Z thickness of base plate

// Docking wall (vertical fin holding the cables)
wall_thk      = 8;     // thickness of the fin (X)
wall_h        = 26;    // height of the fin above base top
wall_y_pos    = 12;    // front edge of fin (Y)

// Cable slots (three slots, sized for common cables)
slot1_d       = 9.5;   // USB-C with modest strain relief
slot2_d       = 7.5;   // Lightning
slot3_d       = 8.5;   // Micro-USB
slot_clear    = 0.4;   // printed clearance already included in d choice

// Slot spacing along X
slot_pitch    = 24;
slot1_x       = 15;
slot2_x       = slot1_x + slot_pitch;
slot3_x       = slot2_x + slot_pitch;

// Slot geometry: teardrop shape (circle + chamfered top) so the
// slot opens upward — cables snap in from the top, no supports.
slot_top_open = 4.0;   // width of the top opening (chord)

// Chamfer / lead-in at slot top edges
lead_in       = 1.2;   // 45° lead-in for easy cable insertion

// Base chamfer at front edge (printability + look)
front_chamfer = 2;

// Anti-slip pads (recessed pockets on the bottom, TPU pads optional)
pad_d         = 10;
pad_depth     = 1.5;
pad_inset     = 8;

// Fillet where fin meets base (implemented as 45° gussets)
gusset_size   = 4;

// Derived
base_top_z    = base_thk;
fin_top_z     = base_top_z + wall_h;

// ---------------- Modules ----------------

// Teardrop slot cutter: circle of diameter d with a V opening at top.
// Built in XZ plane then extruded through the fin thickness.
module teardrop_slot(d, top_open) {
    r = d / 2;
    // half-width of the top opening
    hw = top_open / 2;
    // circle center sits so that the top of circle is below fin top
    // by enough material; we cut from base top upward through fin top.
    translate([0, 0, base_top_z + r])
    rotate([90, 0, 90])          // extrude along X (through fin)
    linear_extrude(height = wall_thk + 2)
    union() {
        circle(r = r);
        // V opening: triangle from circle top region up to top_open width
        polygon(points = [
            [-hw, r - 0.5],
            [ hw, r - 0.5],
            [ 0,  r + 12]
        ]);
    }
}

// 45-degree gusset prism in the YZ plane, extruded along X.
module gusset() {
    translate([0, 0, base_top_z])
    rotate([90, 0, 90])
    linear_extrude(height = wall_thk)
    polygon(points = [
        [0, 0],
        [gusset_size, 0],
        [0, gusset_size]
    ]);
}

// Anti-slip pad pocket (cylinder cut from bottom)
module pad_pocket(x, y) {
    translate([x, y, -0.01])
    cylinder(h = pad_depth + 0.01, d = pad_d);
}

// ---------------- Main body ----------------
difference() {
    union() {
        // Base plate with chamfered front edge (front = Y=0 side)
        difference() {
            cube([base_len, base_wid, base_thk]);
            // front chamfer: cut a 45° wedge along the front edge
            translate([-0.5, -0.5, base_thk - front_chamfer])
            rotate([0, -45, 0])
            translate([0, 0, 0])
            cube([front_chamfer * 2 + 1, base_wid + 1, front_chamfer * 2 + 1]);
        }

        // Vertical fin
        translate([0, wall_y_pos, base_top_z])
        cube([base_len, wall_thk, wall_h]);

        // Gussets on both sides of the fin (front and back)
        for (yy = [wall_y_pos - gusset_size, wall_y_pos + wall_thk]) {
            translate([0, yy, base_top_z])
            gusset();
        }
    }

    // Three teardrop cable slots through the fin
    translate([slot1_x, 0, 0]) teardrop_slot(slot1_d, slot_top_open);
    translate([slot2_x, 0, 0]) teardrop_slot(slot2_d, slot_top_open);
    translate([slot3_x, 0, 0]) teardrop_slot(slot3_d, slot_top_open);

    // Lead-in chamfers at the top of each slot (widen the top opening)
    for (sx = [slot1_x, slot2_x, slot3_x]) {
        translate([sx, wall_y_pos + wall_thk/2, fin_top_z])
        rotate([0, 0, 0])
        // conical lead-in: cut a shallow cone at the slot top
        translate([0, 0, -lead_in])
        cylinder(h = lead_in + 0.5, d1 = slot_top_open + 2*lead_in*2, d2 = slot_top_open);
    }

    // Anti-slip pad pockets on the bottom (4 corners)
    pad_pocket(pad_inset, pad_inset);
    pad_pocket(base_len - pad_inset, pad_inset);
    pad_pocket(pad_inset, base_wid - pad_inset);
    pad_pocket(base_len - pad_inset, base_wid - pad_inset);
}
