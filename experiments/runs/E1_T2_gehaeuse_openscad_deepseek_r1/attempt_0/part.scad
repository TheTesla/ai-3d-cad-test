// Elektronik-Gehäuseunterteil (T2_gehaeuse)
// Einheiten: mm, Z nach oben

$fn = 64;

// --- Hauptmaße ---
outer_x = 66;
outer_y = 46;
outer_z = 26;

wall_t  = 2.5;
floor_t = 2.5;

inner_x = outer_x - 2 * wall_t;  // 61
inner_y = outer_y - 2 * wall_t;  // 41

// --- Schraubdome ---
boss_x = 28;
boss_y = 18;
boss_d = 8;
boss_z0 = 2.5;
boss_z1 = 20.5;
boss_h = boss_z1 - boss_z0;      // 18
boss_embed = 0.5;                // Überlappung mit Boden für saubere Vereinigung

// --- Sacklöcher (Pilotlöcher) ---
pilot_d = 3.2;
pilot_depth = 10;
pilot_z0 = boss_z1 - pilot_depth; // 10.5

// --- Lüftungsschlitze Vorderwand (y negativ) ---
vent_x_positions = [-9, -3, 3, 9];
vent_w = 2;
vent_h = 10;
vent_z0 = 8;
vent_z1 = vent_z0 + vent_h;      // 18

// --- Kabelausschnitt Rückwand (y positiv) ---
cable_w = 12;
cable_h = 6;
cable_z0 = floor_t;              // 2.5
cable_x0 = -cable_w / 2;         // -6

// --- Hilfsmaße für durchgängige Schnitte ---
cut_over = 1;                    // Überstand außerhalb der Außenkontur

module shell() {
    difference() {
        // Außenquader
        translate([-outer_x / 2, -outer_y / 2, 0])
            cube([outer_x, outer_y, outer_z]);

        // Innenraum nach oben offen
        translate([-inner_x / 2, -inner_y / 2, floor_t])
            cube([inner_x, inner_y, outer_z + 5]);
    }
}

module bosses() {
    for (x = [-boss_x, boss_x], y = [-boss_y, boss_y]) {
        translate([x, y, boss_z0 - boss_embed])
            cylinder(h = boss_h + boss_embed, d = boss_d);
    }
}

module pilot_holes() {
    for (x = [-boss_x, boss_x], y = [-boss_y, boss_y]) {
        translate([x, y, pilot_z0])
            cylinder(h = pilot_depth + 1, d = pilot_d);
    }
}

module vent_slots() {
    // Vorderwand liegt bei y in [-23, -20.5]
    for (x = vent_x_positions) {
        translate([x - vent_w / 2,
                   -outer_y / 2 - cut_over,
                   vent_z0])
            cube([vent_w,
                  wall_t + cut_over + 0.5,
                  vent_h]);
    }
}

module cable_cutout() {
    // Rückwand liegt bei y in [20.5, 23]
    translate([cable_x0,
               outer_y / 2 - wall_t - 0.5,
               cable_z0])
        cube([cable_w,
              wall_t + cut_over + 0.5,
              cable_h]);
}

// Ein zusammenhängender Körper
difference() {
    union() {
        shell();
        bosses();
    }
    pilot_holes();
    vent_slots();
    cable_cutout();
}
