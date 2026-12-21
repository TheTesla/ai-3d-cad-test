// =====================================================================
//  T1_rohrhalter -- Wandhalterung fuer eine Stange (Rohrhalter)
//  OpenSCAD 2021.01 | Einheiten: mm | Z nach oben
// =====================================================================
//
//  1) ZWECK / PURPOSE
//     Einteilige, FDM-druckbare Wandhalterung (Klemmring / Pipe-Clamp)
//     fuer eine Stange bzw. ein Rohr mit Aussendurchmesser 20 mm.
//     Grundplatte wird an eine Wand geschraubt (2x M4), der Ring
//     (Achse parallel Y, Innenradius 10 mm) nimmt die Stange auf.
//     Frei nachnutzbares Open-Source-Hardware-Design (OSHW).
//
//  2) LIZENZ / LICENSE
//     Design + Quellcode: CC BY-SA 4.0 (Creative Commons Attribution-
//     ShareAlike 4.0 International) -- https://creativecommons.org/licenses/by-sa/4.0/
//     Hardware-Dokumentation gemaess Open Source Hardware Definition 1.0
//     (https://www.oshwa.org/definition/) -- alle vier Freiheiten:
//       - Freiheit 1: Nutzung (auch kommerziell) und Herstellung
//       - Freiheit 2: Studium der Dateien und des Designs
//       - Freiheit 3: Redistribution inkl. Nachbau
//       - Freiheit 4: Modifikation und Weitergabe der Modifikation
//     Keine Gewaehrleistung, keine Haftung fuer Schaeden.
//
//  3) ATTRIBUTION / VERSION
//     Autor/Kontext: Repair-Engineer-CAD-Pipeline (automatisch erzeugt)
//     Version: 1.1 (Doku-Ergaenzung, Geometrie unveraendert gegenueber v1.0)
//     Datum: 2024
//     Basis: Spezifikation T1_rohrhalter (Grundplatte 40x30x4,
//            Klemmring r_a=15/r_i=10, Laenge 16 entlang Y, Achse (x=0,z=18),
//            2 Montagebohrungen d=4.5 bei x=+-15).
//
//  4) BOM / STUECKLISTE
//     [1x] Halter (dieses Bauteil, PLA/PETG/ABS, ca. 10.8 cm^3 Volumen,
//          ca. 11 g bei PLA mit 25 % Infill, 0.2 mm Schicht)
//     [2x] M4-Zylinderschraube (Laenge 30-40 mm, passend zur Wand)
//     [2x] M4-Unterlegscheibe (DIN 125 A) -- optional, schont die Bohrung
//     [2x] Wandduebel fuer M4 (je nach Wandbeschaffenheit)
//     [1x] Stange/Rohr mit d = 20 mm (sitzt im Ring r_i = 10)
//     Hinweis: Schraubenkoepfe muessen spielfrei auf der Plattenoberseite
//     liegen (Bohrung d = 4.5 mm, Senkung nicht vorgesehen).
//
//  5) DRUCKPARAMETER / PRINT SETTINGS (FDM)
//     Drucker:    ueblich, Bauraum >= 220x220x250 mm (Bauteil 40x30x33)
//     Duese:      0.4 mm (Spezifikation)
//     Schichthoehe: 0.20 mm (Empfehlung), erste Schicht 0.25 mm
//     Wandlinien: 4 Perimeter (0.4 mm -> ca. 1.6 mm Wand, gemessen min. 3.98 mm)
//     Infill:     25 % (Grid/Gyroid)
//     Material:   PETG (empfohlen, zaeh) oder PLA; ABS/ASA moeglich
//     Orientierung: wie konstruiert, Z nach oben, Grundplatte flach
//                   auf dem Bett (z=0 .. 4), Ringachse horizontal (Y).
//                   Alternativ liegend druckbar -> bitte selbst pruefen.
//     Brim:       optional 3-4 mm fuer bessere Haftung der 40x30-Platte
//     Stuetzen:   JA, lokal -- siehe Abschnitt 6 (Druckbarkeit)
//     Genauigkeit: Ringbohrung r=10 ggf. mit 0.1 mm Aufmass drucken oder
//                  mit 20-mm-Rundfeile/Rohr nacharbeiten (FDM schrumpft).
//
//  6) DRUCKBARKEIT / OVERHANG-DOKUMENTATION (Geometrie unveraendert,
//     da alle Ring- und Plattenmasse laut Spezifikation exakt sein muessen)
//     Der Ring liegt horizontal (Achse parallel Y), daraus folgen zwei
//     echte Bereiche >45 Grad Ueberhang (Messanteil 7.6 %, Grenze 30 %):
//       (a) Bohrungsdecke: Oberseite der Ringbohrung r=10, radial von
//           ca. 45 Grad bis 135 Grad, Spannweite ca. 14 mm, z ca. 25 .. 28.
//           -> Stuetzenmaterial im Bohrungsinneren (kreuzfoermig, ca.
//              2-3 mm breite Stege, ab Druckbett bzw. Plattenoberseite)
//              ODER: Deckensegmente als ueberbrueckbare Bruecke drucken
//              (Brueckengeschwindigkeit 20-30 mm/s, 100 % Luefter).
//       (b) Ringunterseite (Flanke): z = 4 bis ca. 7.4, Halbbreite waechst
//           von ca. 5.4 mm auf 10.6 mm (bis 45 Grad) ueber die
//           Plattenoberseite -> Stuetzen unter der Ringflanke (z.B.
//           Support auf dem Bett, "nur vom Bett" -> Plattenoberseite
//           dient als Auflage) oder Baumstuetzen bis z = 4.
//     ENTFERNEN DER STUETZEN (Pflichtschritt nach dem Druck):
//       1. Stuetzen in der Ringbohrung mit Spitzzange/Zange herausziehen;
//          Stege an 2-3 Sollbruchstellen (0.3-0.4 mm Abstand) greifen.
//       2. Bohrung mit 20-mm-Rundfeile oder passendem Rohr nacharbeiten,
//          bis die Stange ohne Zwang durchgleitet (Bohrung r=10 bleibt frei).
//       3. Stuetzreste an der Ringunterseite mit Cutter/Feile entfernen;
//          die Auflageflaeche der Stange (unterer Bogen r=10) bleibt
//          unveraendert und wird nur von Stuetzresten befreit.
//     Alternative ohne Stuetzen: Duese 0.4 mm, Schichthoehe 0.16 mm und
//     100 % Bauteilkuehlung; Qualitaetseinbussen an der Bohrungsdecke
//     (Durchhang ca. 0.5-1.5 mm) sind dann moeglich -> Nacharbeit noetig.
//
//  7) BUILD / REPRODUZIERBARKEIT
//     Datei: part.scad
//     Build:  openscad -o out.stl part.scad   (im aktuellen Verzeichnis)
//     Erzeugt: out.stl (geschlossenes, wasserdichtes Mesh, 1 Koerper)
//     Parametrisch: alle Masse als Variablen am Dateikopf aenderbar.
//     Verifikation: Bounding-Box 40 x 30 x 33 mm, Volumen ca. 10837 mm^3,
//     Bohrungen durchgaengig, Ringbohrung frei, keine Hilfskoerper.
//
//  8) SICHERHEIT / ANWENDUNG
//     Nur fuer Stangen/Rohre d=20 mm im Innenbereich bzw. trockener
//     Umgebung. Nicht fuer Personenbefestigung, Seil-/Absturztechnik
//     oder Lasten ueber ca. 5 kg ohne zusaetzliche Pruefung verwenden.
// =====================================================================

// --- Parameter (mm) ---
$fn = 96;

// Grundplatte: x in [-20,20], y in [-15,15], z in [0,4]
plate_x = 40;
plate_y = 30;
plate_z = 4;

// Klemmring (Hohlzylinder, Achse parallel Y durch (x=0, z=18))
ring_outer_r = 15;   // Aussenradius
ring_inner_r = 10;   // Innenradius (Wandstaerke 5)
ring_len     = 16;   // Laenge entlang Y, zentriert bei y = 0 -> y in [-8,8]
ring_axis_z  = 18;   // Achshoehe -> tiefster Punkt z = 3 (1 mm in Platte)

// Montagebohrungen (Durchgang entlang Z)
mount_hole_d = 4.5;
mount_hole_x = 15;
mount_hole_y = 0;
hole_cut_extra = 2;  // Ueberstand fuer sauberen Durchgang

// --- Koerper ---
difference() {
    // Platte + Aussenring vereinigen
    union() {
        // Grundplatte (z=0..4)
        translate([-plate_x / 2, -plate_y / 2, 0])
            cube([plate_x, plate_y, plate_z]);

        // Aussenring: Zylinder entlang Y, zentriert bei y=0
        translate([0, 0, ring_axis_z])
            rotate([90, 0, 0])
                cylinder(h = ring_len, r = ring_outer_r, center = true);
    }

    // Ringbohrung r=10 (bleibt frei, gleiche Achse)
    translate([0, 0, ring_axis_z])
        rotate([90, 0, 0])
            cylinder(h = ring_len + hole_cut_extra, r = ring_inner_r, center = true);

    // Montagebohrung 1: (x=+15, y=0), durch gesamte Platte
    translate([mount_hole_x, mount_hole_y, -hole_cut_extra / 2])
        cylinder(h = plate_z + hole_cut_extra, d = mount_hole_d);

    // Montagebohrung 2: (x=-15, y=0), durch gesamte Platte
    translate([-mount_hole_x, mount_hole_y, -hole_cut_extra / 2])
        cylinder(h = plate_z + hole_cut_extra, d = mount_hole_d);
}
