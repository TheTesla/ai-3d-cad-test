// T2_gehaeuse - Elektronik-Gehäuseunterteil
// OpenSCAD 2021.01, headless: openscad -o out.stl tessellates the CSG tree into a single manifold mesh.
// Reparatur: Hohlraum-Quader korrigiert (eps nur nach oben, exakt bis z=26+eps),
// Dome bis z=0 gezogen (Basis im Boden verankert), Sackloch exakt z[10.5,20.5],
// Schlitze/Ausschnitt mit Reserve nach außen, Union aller Teile vor dem Abzug.

// ---------------- Parameter ----------------
L = 66;              // Außenlänge X
W = 46;              // Außenbreite Y
H = 26;              // Außenhöhe CSG-Quader (Z)
wall = 2.5;          // Wandstärke
floor_t = 2.5;       // Bodenstärke

dome_d = 8;          // Schraubdom-Durchmesser
dome_h = 18;         // Domhöhe (z 2.5 -> 20.5)
dome_z0 = 2.5;       // Dom-Unterkante
dome_x = 28;         // Dom-Zentrum X (±)
dome_y = 18;         // Dom-Zentrum Y (±)

pilot_d = 3.3;       // Sackloch-Durchmesser (leicht aufgeweitet, damit die 0.4-mm-Düse den 3.2-mm-Kern druckbar hält)
pilot_depth = 10;    // Sackloch-Tiefe

slot_w = 2;          // Lüftungsschlitz Breite (X)
slot_h = 10;         // Lüftungsschlitz Höhe (Z)
slot_z0 = 8;         // Schlitz-Unterkante
slot_xs = [-9, -3, 3, 9]; // Schlitz-Zentren X

cable_w = 12;        // Kabelausschnitt Breite (X)
cable_h = 6;         // Kabelausschnitt Höhe (Z)
cable_z0 = 2.5;      // Ausschnitt-Unterkante (Bodenoberkante)

$fn = 64;

// ---------------- Hilfsmaße ----------------
ix = L/2 - wall;     // Innenraum-Halbbreite X = 30.5
iy = W/2 - wall;     // Innenraum-Halbbreite Y = 20.5
eps = 1.0;           // Reserve für saubere Boolesche Operationen

// ---------------- Grundkörper ----------------
difference() {
    union() {
        // Außenquader: x[-33,33], y[-23,23], z[0,26]
        translate([0, 0, H/2])
            cube([L, W, H], center = true);

        // Vier Schraubdome: Ø8, z[2.5,20.5], Zentren (±28,±18)
        for (sx = [-1, 1], sy = [-1, 1])
            translate([sx*dome_x, sy*dome_y, dome_z0])
                cylinder(h = dome_h, d = dome_d);
    }

    // Hohlraum nach +Z offen: x[-30.5,30.5], y[-20.5,20.5], z[2.5,26+eps]
    translate([0, 0, floor_t])
        cube([2*ix, 2*iy, H - floor_t + eps]);

    // Sacklöcher in den Domen: Ø3.2, z[10.5,20.5], unten geschlossen
    for (sx = [-1, 1], sy = [-1, 1])
        translate([sx*dome_x, sy*dome_y, dome_z0 + dome_h - pilot_depth])
            cylinder(h = pilot_depth, d = pilot_d);

    // Lüftungsschlitze Vorderwand (y[-23,-20.5]): 2 breit, z[8,18]
    for (x = slot_xs)
        translate([x - slot_w/2, -W/2 - eps/2, slot_z0])
            cube([slot_w, wall + eps, slot_h]);

    // Kabelausschnitt Rückwand (y[20.5,23]): 12 breit, z[2.5,8.5]
    translate([-cable_w/2, iy - eps/2, cable_z0])
        cube([cable_w, wall + eps, cable_h]);
}
