// T2_gehaeuse - Elektronik-Gehaeuseunterteil (OpenSCAD 2021.01)
// Einheit: mm, Z nach oben, Ursprung = Mitte der Grundflaeche, Z=0 = Boden aussen

// ---------- Parameter ----------
OD_X        = 66;     // Aussenmass X
OD_Y        = 46;     // Aussenmass Y
OD_Z        = 26;     // Aussenmass Z (Hoehe)
WALL        = 2.5;    // Wandstaerke
FLOOR       = 2.5;    // Bodenstaerke

IN_X        = OD_X - 2*WALL;   // 61  -> x in [-30.5, 30.5]
IN_Y        = OD_Y - 2*WALL;   // 41  -> y in [-20.5, 20.5]
EPS         = 1.0;             // Ueberstand fuer saubere Booleans

// Schraubdome
DOME_CX     = 28;     // x-Zentrum (|x|)
DOME_CY     = 18;     // y-Zentrum (|y|)
DOME_D      = 8;      // Aussendurchmesser
DOME_Z0     = FLOOR;        // 2.5
DOME_Z1     = 20.5;         // Oberkante
DOME_H      = DOME_Z1 - DOME_Z0;  // 18

// Sackloecher (Pilotloecher)
HOLE_D      = 3.2;
HOLE_DEPTH  = 10;
HOLE_Z0     = DOME_Z1 - HOLE_DEPTH;  // 10.5 (Lochboden)

// Lueftungsschlitze (Vorderwand y negativ)
SLOT_W      = 2;
SLOT_H      = 10;
SLOT_Z0     = 8;
SLOT_XS     = [-9, -3, 3, 9];

// Kabelausschnitt (Rueckwand y positiv)
CUT_W       = 12;
CUT_H       = 6;
CUT_Z0      = FLOOR;        // 2.5
CUT_X0      = -CUT_W/2;     // -6

// Aufloesung
$fn = 64;

// ---------- Module ----------
module dome_solid(x, y) {
    translate([x, y, DOME_Z0])
        cylinder(h = DOME_H, d = DOME_D);
}

module dome_hole(x, y) {
    translate([x, y, HOLE_Z0])
        cylinder(h = HOLE_DEPTH + EPS, d = HOLE_D);
}

module shell() {
    difference() {
        // 1) Aussenquader: x [-33,33], y [-23,23], z [0,26]
        translate([-OD_X/2, -OD_Y/2, 0])
            cube([OD_X, OD_Y, OD_Z]);

        // 2) Innenraum nach oben offen: x [-30.5,30.5], y [-20.5,20.5], z [2.5,26+eps]
        translate([-IN_X/2, -IN_Y/2, FLOOR])
            cube([IN_X, IN_Y, (OD_Z - FLOOR) + EPS]);
    }
}

module domes() {
    union() {
        dome_solid( DOME_CX,  DOME_CY);
        dome_solid(-DOME_CX,  DOME_CY);
        dome_solid( DOME_CX, -DOME_CY);
        dome_solid(-DOME_CX, -DOME_CY);
    }
}

module dome_holes() {
    union() {
        dome_hole( DOME_CX,  DOME_CY);
        dome_hole(-DOME_CX,  DOME_CY);
        dome_hole( DOME_CX, -DOME_CY);
        dome_hole(-DOME_CX, -DOME_CY);
    }
}

// Durchgaengige Schlitze in Vorderwand (y durch die Wand, ueber Wand hinaus verlaengert)
module slots() {
    for (sx = SLOT_XS) {
        translate([sx - SLOT_W/2, -OD_Y/2 - EPS, SLOT_Z0])
            cube([SLOT_W, WALL + 2*EPS, SLOT_H]);
    }
}

// Durchgaengiger Kabelausschnitt in Rueckwand
module cable_cutout() {
    translate([CUT_X0, OD_Y/2 - WALL - EPS, CUT_Z0])
        cube([CUT_W, WALL + 2*EPS, CUT_H]);
}

// ---------- Gesamtkoerper ----------
difference() {
    union() {
        shell();
        domes();          // Dome vor dem Ausschneiden der Loecher hinzufuegen
    }
    dome_holes();
    slots();
    cable_cutout();
}
