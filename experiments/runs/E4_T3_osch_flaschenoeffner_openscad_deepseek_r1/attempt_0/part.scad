// Open-Source Flaschenöffner-Schlüsselanhänger
// OpenSCAD 2021.01 headless: openscad -o out.stl part.scad
// Einheiten: mm, Z nach oben

$fn = 64;

// --- Parameter ---
L = 70;            // Plattenlänge X
W = 32;            // Plattenbreite Y
T = 6;             // Plattendicke Z
R = 5;             // Außenecken-Radius (XY-Ebene)

cut_x0 = 19;       // Öffner-Aussparung X-Start
cut_x1 = 35;       // Öffner-Aussparung X-Ende (offen nach +X)
cut_y  = 8;        // halbe Aussparungsbreite in Y (Breite 16)

hole_d  = 6;       // Ringloch-Durchmesser
hole_cx = -25;     // Ringloch-Zentrum X
hole_cy = 0;       // Ringloch-Zentrum Y

eps = 1;           // Übermaß für saubere Durchgänge

// --- Grundkörper: abgerundete Platte 70 x 32 x 6, zentriert in XY ---
// Rechteck mit Eckenradius R via Hull der 4 Kreise an den Eckzentren
cx = L/2 - R;      // 30
cy = W/2 - R;      // 11

module plate_2d() {
    hull() {
        translate([-cx, -cy]) circle(r = R);
        translate([ cx, -cy]) circle(r = R);
        translate([-cx,  cy]) circle(r = R);
        translate([ cx,  cy]) circle(r = R);
    }
}

module plate_3d() {
    linear_extrude(height = T)
        plate_2d();
}

// --- Gesamtkörper ---
difference() {
    plate_3d();

    // Flaschenöffner-Aussparung, durch volle Dicke, offen nach +X
    translate([cut_x0, -cut_y, -eps])
        cube([cut_x1 - cut_x0, 2*cut_y, T + 2*eps]);

    // Schlüsselringloch, Durchgang entlang Z
    translate([hole_cx, hole_cy, -eps])
        cylinder(h = T + 2*eps, d = hole_d);
}
