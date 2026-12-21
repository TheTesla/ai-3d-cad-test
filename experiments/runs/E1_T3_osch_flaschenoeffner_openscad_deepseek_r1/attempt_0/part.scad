// Open-Source Flaschenöffner-Schlüsselanhänger
// Einheiten: mm, Z nach oben
// Ausführen: openscad -o out.stl part.scad

$fn = 64;

// --- Parameter ---
plate_x     = 70;    // Plattenlänge X
plate_y     = 32;    // Plattenbreite Y
plate_z     = 6;     // Plattendicke Z
corner_r    = 5;     // Eckenradius (vertikale Außenecken)

cutout_x_min = 19;   // Beginn der Aussparung (offen zur +X-Seite)
cutout_y_half = 8;   // halbe Höhe der Aussparung in Y

hole_d      = 6;     // Durchmesser Schlüsselringloch
hole_x      = -25;   // Lochzentrum X
hole_y      = 0;     // Lochzentrum Y

// --- 2D-Grundfläche: abgerundetes Rechteck 70 x 32, Eckenradius 5 ---
module plate_2d() {
    hull() {
        translate([-plate_x/2 + corner_r, -plate_y/2 + corner_r]) circle(r = corner_r);
        translate([ plate_x/2 - corner_r, -plate_y/2 + corner_r]) circle(r = corner_r);
        translate([-plate_x/2 + corner_r,  plate_y/2 - corner_r]) circle(r = corner_r);
        translate([ plate_x/2 - corner_r,  plate_y/2 - corner_r]) circle(r = corner_r);
    }
}

// --- Körper mit Ausschnitt und Durchgangsloch ---
difference() {
    // Platte, z in [0, plate_z]
    linear_extrude(height = plate_z)
        plate_2d();

    // Flaschenöffner-Ausschnitt: x in [19, 35], y in [-8, 8], durch volle Dicke,
    // offen zur +X-Seite (Rechteck über die Plattenkante hinaus verlängert)
    translate([cutout_x_min, -cutout_y_half, -1])
        cube([plate_x/2 - cutout_x_min + 5, 2*cutout_y_half, plate_z + 2]);

    // Schlüsselringloch: Durchmesser 6, Zentrum (-25, 0), durch volle Dicke
    translate([hole_x, hole_y, -1])
        cylinder(h = plate_z + 2, d = hole_d);
}
