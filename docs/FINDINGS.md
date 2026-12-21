# Eigene Erkenntnisse (Evidenzbasis)

Alle Punkte sind **[EIGENE ERKENNTNIS]** aus den Rohdaten (`experiments/results/`). Zahlen beziehen
sich auf die Primäranalyse (E1 mit v2-Rescues, E2 mit v2-Präferenz). Einschränkungen siehe unten.

## F1 Modellfähigkeit dominiert Tool-Wahl (E1; auswertungsabhängige Effektgröße)
- E1: 42 Zellen (2 Modelle × 7 Tools × 3 Aufgaben). `spec_ok` / `functional_ok` in der
  Primäranalyse (v2-Cheatsheet + Token-Rescue): **GLM 10/21 (48 %)**, **DeepSeek 20/21 (95 %)**.
  Sensitivitätsanalyse: strenger Erstlauf (8192 Tokens, v1-Doku, Truncation=Fehlschlag) **GLM 10/21
  vs. DeepSeek 14/21**; korrigierte Doku ohne Token-Rescue 10/21 vs. 17/21; primär 10/21 vs. 20/21.
  Die Richtung ist stabil, die Effektgröße je nach Auswertungsregel 4–10 Zellen.
- DeepSeek scheitert primär nur in `T1_rohrhalter/xyzcadrs` an einer Probe (Bohrung schneidet
  Ringwand); GLM scheitert in 11/21 Zellen, v. a. T1 (2/7), Fuzzyometry (0/3 auch nach v2),
  build123d T2/T3, SolidCraft T2 (API-Halluzination), CadQuery T1 und FreeCAD T1.
- Nach Aufgaben (primär): GLM T1 2/7, T2 4/7, T3 4/7; DeepSeek T1 6/7, T2 7/7, T3 7/7.
- Kosten: Median Tokens GLM 2 498 vs. DeepSeek 5 698; Median Modell-Latenz 3,6 s vs. 22,2 s;
  Build-Zeit-Median 1,6 s vs. 1,2 s. Der Modellunterschied ist größer als alle Tool-Unterschiede,
  aber die Konfundierung durch Rescue/v2 muss mitgelesen werden (siehe F4/F6).

## F2 Tool-Erfolg bei Single-Shot (E1, primär)
- OpenSCAD 5/6, CadQuery 5/6, FreeCAD 5/6, build123d 4/6, SolidCraft 4/6, xyzcadrs 4/6,
  xyzcadrs+fuzzyometry 3/6 (alle 3 DeepSeek; GLM 0/3).
- Fehlerklassen E1 (42, primär): ok 30, spec_probes 8, spec_bbox 1, spec_volume 1, api 1,
  syntax 1. **Build-Erfolg 40/42**, aber nur 30/42 spezifikationskonform: Die meisten Fehler sind
  semantische Geometriefehler, keine Kompilierfehler. Einschränkung: 9/12 nicht-spec-konforme
  Zellen haben probe_acc ≥0,88 (meist 21/22), d. h. die Binärmetrik kippt an lokalisierten
  Einzelprobe-Fehlern; einige sind im Code als echte Fehler verifiziert (Bohrung schneidet Ring,
  verschobener Slot, fehlender Boden), ein Teil der Grenzfälle könnte aber Probe-sensitiv sein.

## F3 Typische Fehlermechanismen (qualitative Analyse der Artefakte)
- **Koordinaten-/Rotationsfehler:** FreeCAD GLM dreht Zylinder um +90° um X (Achse zeigt −Y), Ring
  liegt bei y=−24…8 statt −8…8 (Bbox y=39 statt 30). build123d GLM: `Box(...).translate(...)` in
  `Mode.SUBTRACT` verschiebt die Kavität nicht → Boden fehlt; Lüftungsschlitze werden zu weit außen
  platziert (nur Außenhälfte der Wand geschnitten).
- **Top-Face-Boolean-Falle:** CadQuery GLM wählt `.faces(">Z")` nach dem Union und schneidet
  Montagebohrungen durch die obere Ringfläche → Ringwand bei x=15 zerstört (Probe 14.5/0/18 void).
- **Implizite Felder:** xyzcadrs DeepSeek/GLM definieren eine unendliche Zylinderbohrung (ohne
  z-Begrenzung) und schneiden damit den Ring; Fuzzyometry GLM nutzt `max` für Union (siehe F10).
- **API-Halluzination:** SolidCraft GLM ruft `d.combine(...)` statt `d.cmd.solid.combine(...)`.
- **Sketch-Zentrierung:** build123d GLM setzt den Öffner-Ausschnitt bei x=54 statt 27 → nur teilweise
  geschnitten (2 Probes solid).
Diese Fehler sind typisch räumlich-dimensionale Semantikfehler, die ein reiner Syntaxcheck nicht findet.

## F4 Reasoning-Token-Budget ist eine Konfundierung (E1-Pretest, E9)
- 5/21 DeepSeek-Zellen verbrauchten im Erstlauf **8 192/8 192 Completion-Tokens vollständig im
  Reasoning** (`reasoning_tokens=8192`), Content leer oder nach 51 Zeichen abgeschnitten → als
  `parse` gewertet. Mit `max_tokens=32768` wiederholt: **5/5 spec_ok + functional_ok**.
- In E9 (offener Brief, OpenSCAD, DeepSeek) reichten auch 32768 Tokens nicht: 32 768/32 768 im
  Reasoning, Content leer. Mit `max_tokens=65536` bestand der Lauf (50 684 Completion-Tokens,
  47 716 Reasoning). Offene Aufgaben brauchen deutlich größere Budgets als enge Spezifikationen.
- Konsequenz: max_tokens muss Reasoning-Modelle abdecken; Truncation-Rate ist Teil der Ergebnisse.
  GLM (non-reasoning) war von diesem Artefakt nicht betroffen.

## F5 Deterministischer Reparatur-Loop: Richtungshinweis, nicht signifikant (E2)
- 42 Zellen: initial 30/42 (71 %) → nach bis zu 3 Reparaturrunden **35/42 (83 %)**;
  5 verbessert, 0 in `functional_ok` verschlechtert; exakter McNemar **p = 0,0625** (auf α=0,05
  nicht signifikant, n klein).
- GLM 10→14/21, DeepSeek 20→21/21. Verteilung: 30 Zellen ohne Reparatur, 4 mit 1, 1 mit 2,
  7 mit 3 Reparaturen (alle erfolglos; bis >20k Tokens pro Zelle).
- Reparaturen können Regressionen erzeugen: Bei 5 GLM-Zellen führte die Reparatur zu `syntax`
  (vorher baute der Code) – eine Build-Regression, die die Binärmetrik `functional_ok` nicht
  anzeigt, weil die Zellen vorher schon `false` waren.
- Feedback war rein deterministisch (Compiler-Log + Metriken/Probes), kein LLM-Reviewer.
- Im E4-Teilset (12 Zellen) erreicht E2 **11/12** bei Median 3 835 Tokens vs. E4 10/12 bei 14 391.

## F6 Cheatsheet-Grounding ist entscheidend – und fehleranfällig (E3 + v2-Audit)
- E3 (ohne Cheatsheet, T1, SolidCraft/xyzcadrs/fuzzyometry × 2 Modelle): **0/6 build/spec_ok**,
  Fehlerklassen api (3), runtime (2), parse (1). Mit Cheatsheet waren dieselben Kombinationen
  teils erfolgreich (SolidCraft GLM+DS, Fuzzy DS v2, xyzcadrs teils).
- **Eigener Doku-Fehler:** Das fuzzyometry-Cheatsheet behauptete anfangs `max(a,b)` als Union.
  Bei SDF-Konvention (negativ=innen) ist Union `min`; `max` ist Intersection. 6 Fuzzy-E1-Zellen
  litten darunter; nach Korrektur (v2) verbesserte sich DeepSeek von 0/3 auf **3/3**, GLM blieb
  0/3 (Probes/Volumen). Lehre: Cheatsheets müssen semantisch mit Referenz-Probes getestet werden.

## F7 Rollen-Pipeline: kein Qualitätsgewinn, deutliche Mehrkosten (E4)
- 12 Zellen (2 Tools OpenSCAD/CadQuery × 3 Aufgaben × 2 Modelle): GLM 4/6, DeepSeek 6/6
  → zusammen **10/12**. Vergleich im selben Zellset: E1 10/12, **E2 11/12**, E4 10/12; Median
  Tokens 2 928 / 3 835 / **14 391**. Gegenüber E1 zwei Richtungswechsel (GLM OpenSCAD T1
  fail→pass, T2 pass→fail; netto 0).
- 1–2 CAD-Versuche; Reviewer lieferte teils `unknown`/falsche Fails; OSH-Auditor vergab 8/8
  (Deckeneffekt, wie deterministischer Doku-Score in E1). Der faire Vergleichsarm ist E2
  (Pipeline+Reparatur vs. deterministischer Reparatur-Loop), den E4 nicht übertrifft.
- Rollen strukturieren Artefakte, verbessern in dieser Stichprobe aber weder spec_ok noch
  functional_ok; der Reviewer-Beitrag ist nicht isoliert (Folgeexperiment: Pipeline ohne Reviewer).

## F8 OSHW-Paket: explizite Checkliste → vollständig (E1 T3; E9)
- T3 in E1: **alle 14 Einzelläufe** erreichten deterministisch 8/8 Punkte (Lizenz, README,
  Druckparameter, BOM, Quelle, Build-Anleitung, Attribution, OSHW-Freiheiten) – unabhängig davon,
  ob die Geometrie bestand. Die Dokumentationspflicht war im Prompt explizit aufgezählt.
- E9 (offener Brief, ohne feste Maße/Liste): **alle 4 Pakete** erreichen 8/8, aber nur **2/4**
  sind geometrisch druckbar/funktional (beide DeepSeek). GLM: OpenSCAD 2 Körper, Wanddicke p5
  0,96 mm; CadQuery Build-Fehler. Dokumentation ist also mit expliziter Dateiliste auch offen
  erreichbar, Geometrie bleibt der Engpass.

## F9 Tool-Mikrobenchmark (E7, von mir implementierte Referenzgeometrie)
- Build-Zeit-Median: OpenSCAD 0,20 s; FreeCAD 0,20 s; SolidCraft 0,20 s; xyzcadrs 0,81 s;
  xyzcadrs+fuzzy 1,42 s; CadQuery 1,63 s; build123d 1,63 s; xyzcad (Legacy) 18,1 s.
- Alle 7 geprüften Tools (inkl. Legacy) liefern wasserdichte, deterministische Meshes und
  funktionierende Parameteränderung L=20→30; Volumenfehler: B-Rep ~0 %, implizit ~1,4 %
  (Auflösung 0,5 mm, Marching Cubes). LOC 5–15 (ohne Boilerplate-Vergleichbarkeit).
- Tool-Overhead (0,2–1,6 s) ist klein gegenüber Modell-Latenz (3,6–22 s) und Reasoning.

## F10 Reproduzierbarkeit (E8)
- 3 Repeats × 2 Temperaturen (0,2/0,8) × 2 Tools × 2 Modelle, T1: Erfolgsquote stabil
  (GLM OpenSCAD 3/3 bei beiden Temperaturen; GLM CadQuery 0/3 bei beiden; DeepSeek 3/3 überall),
  **aber** Probe-Genauigkeit variiert (GLM CadQuery 0,64–0,95 bei T=0,2; 0,95 bei T=0,8).
- Ein Einzellauf kann also bei knapp verfehlten Probes kippen; Temperatur hatte in dieser
  kleinen Stichprobe keinen erkennbaren Effekt auf die Binärerfolge.

## F11 Reviewer- und Selbstbewertungs-Kalibrierung (E5/E6/E9-Judges)
- E5 (8 injizierte Defekte + 2 saubere Referenzen): Beide Modelle erkennen alle 6 Defekte
  (Sensitivität 6/6); ohne Metriken klassifiziert jedes Modell eine saubere Referenz falsch als
  `fail` (Spezifität 1/2); mit Rohmetriken sind beide 8/8 korrekt (Spezifität 2/2). Defekte waren
  code-sichtbar; für subtile Meshing-Defekte ist die Sensitivität nicht getestet.
- E6 (6 Artefakte: 3 Erfolge, 3 Fehlschläge): GLM code_only 5/6 korrekt (FP 1/3) → mit Metriken
  4/6 (FP 2/3), mittlere Konfidenz 75→89; DeepSeek code_only 4/6 (FP 1/3, FN 1/3) → mit Metriken
  6/6 korrekt (FP 0, FN 0), Konfidenz 80,7→93. Evidenz hilft also DeepSeek, nicht GLM; steigende
  Konfidenz ist kein Korrektheitsbeweis.
- E9-Judges: GLM-Gutachter bewertet GLM-Entwürfe mit Funktion 4/5 vs. DeepSeek-Gutachter 1–2,5/5;
  bei DeepSeek-Entwürfen beide hoch (4–5) → modellabhängige Bewertungsverzerrung trotz
  anonymisierter Artefakte.

## F12 OOM-Prozess (eigener Beitrag)
- Login-Shell hat in diesem Setup kein endliches cgroup-`memory.max` („max“), Slurm-Session 3001
  hat `SLURM_MEM_PER_NODE=17425` MB, 5 Kerne. `free` zeigt Host-RAM (850 GB) – unbrauchbar.
- Eigener Guard (`experiments/oom_guard.py`): Prozessgruppe, RSS-Summe aller Kinder, Cap 3 200 MB,
  `oom_score_adj=800`, Timeout, Temp-Datei-Logs; Fehlertest: 150-MB-Cap killt Hog bei 209 MB Peak
  (Exit −9, `oom_guard_killed=true`).
- In allen bisherigen Läufen: maximaler Peak-RSS **468 MB** (also weit unter Cap); kein OOM-Kill,
  keine OOM-Kills durch Kernel. Der Guard schützt dennoch vor pathologischen Generierungen
  (z. B. zu feine implizite Auflösung) und hält Batches reproduzierbar.

## F13 Visuelle Gegenprobe (E1-Bilder, E2, E9)
- Die automatisch aus den STL-Dateien gerenderten Vergleichsbilder (`experiments/render_figures.py`,
  `docs/VISUAL_ANALYSIS.md`) bestätigen die Fehlerklassen: grobe Lage-/Geometriefehler (GLM/FreeCAD
  T1 9 mm verschoben, GLM/build123d T2 geschlossenes Gehäuse) vs. Grenzfälle mit 21/22 Probes bei
  Bbox 0 mm, die im Bild kaum von grünen Zellen zu unterscheiden sind. E9: 4× Doku-Score 8/8, aber
  nur 2/4 druckbar. Kriterienkritik führte zur Korrektur des Overhang-Schwellen-Doku-Fehlers
  (0,25 → tatsächlich 0,30) und zur Einordnung des OSH-Scores als Doku-Compliance-Maß.

## F14 Komplexe Werkstücke: E11 (3 Disziplinen × alle 7 Tools)
- Deterministischer Referenzbenchmark (ich implementierte jedes Werkstück in jedem Tool, 2 Builds +
  Variante): D1 Lagerbock (Mechanik), D2 Gehäuse mit Bossen/Schlitzen/Kühlrippen (Elektronik),
  D3 organischer Griff aus 18 Kugeln/SDF-Blends. **Alle 21 Tool×Werkstück-Kombinationen bestehen
  `spec_ok`**; Unterschiede liegen in Zeit, RAM, LOC, Parametrik, Mesh und Glätte
  (`docs/COMPLEX_BENCHMARK.md`).
- 100-Punkte-Rubrik: FreeCAD gewinnt Mechanik (98,6) und Elektronik (97,2); xyzcadrs gewinnt
  Organik (88,9) vor xyzcadrs+fuzzy (87,2; glätteste Oberfläche mit 0,7 % Kanten >45 %, aber
  +3,3 % Volumen durch SDF-Blends). OpenSCAD ist in D1/D2 Zweiter, in D3 mit 66,8 s und 632 MB
  letzter (CSG vieler Kugeln teuer). build123d (4/4/5), CadQuery (5/6/6), SolidCraft (3/3/4,
  konsistentester Allrounder). FreeCADs 4 MB Peak-RSS in D1 ist ein Messartefakt; Vorsprung bleibt
  ohne RAM-Punkte.

## F15 LLM auf komplexem Werkstück: E12 (D1, alle 7 Tools)
- Single-Shot (T=0,2, max_tokens 32768, Cheatsheet, kein Repair): **GLM 7/7**, **DeepSeek 6/7**.
  Einziger Fehler: DeepSeek/OpenSCAD erzeugt ein doppeltes Top-Level-`union()` (einmal ungeschnitten)
  plus `difference()`; das äußere Union füllt die Bohrungen wieder zu → Volumen +23,1 %, Probes
  10/14, Bbox korrekt (`spec_volume`). Beide Modelle brauchen für die präzise D1-Spezifikation
  keine Reasoning-Rescues; GLM: Median 2170 Tokens/2,4 s, DeepSeek 6483 Tokens/17,3 s.
- Kontrast zu E1: dort GLM 10/21 vs. DeepSeek 20/21 auf einfacheren Aufgaben; auf der
  vollständig koordinatenspezifizierten D1-Aufgabe dreht sich das Bild (n=7 je Modell, nur ein
  diskordantes Paar → keine Signifikanzaussage). Modellunterschiede sind aufgabenabhängig.

## F16 Anspruchsvolles Ingenieurbauteil: E16 Getriebe-Zahnrad (alle 7 Tools)
- D4 Stirnzahnrad (N=17→19, Modul 2,5, Nabe, Passfeder-Nut, 6 Leichtbaulöcher) in allen 7 Tools
  identisch und erfolgreich (Basis + Variante); Punkte OpenSCAD 90,8, FreeCAD 89,3, xyzcadrs 88,0,
  fuzzy 87,9, SolidCraft 85,9, build123d 81,2, CadQuery 81,0. E12-D3 (Organik): GLM 5/7, DeepSeek 6/7.
- Nature-Stil-Manuskript `publication/NATURE_PAPER.md` formuliert Forschungsfrage, Erkenntnisse
  (Semantikfehler statt Kompilierfehler; Aufgabenabhängigkeit von Modell/Kernel; Messdisziplin)
  und Conclusion.

## F17 Weitere anspruchsvolle Bauteile: E16 D5–D7 (alle 7 Tools)
- D5 Kreiselpumpe-Laufrad, D6 Faltenfilter, D7 Kettenrad: alle 21 Tool×Bauteil-Kombinationen
  bestehen Basis und Variante (wasserfest, 1 Körper, Bbox ±1,5 mm, Volumen ±5/8 %, Probes,
  Determinismus). Sieger: FreeCAD D5 (96,6) und D7 (93,5), OpenSCAD D6 (92,5) und D4 (90,8);
  SolidCraft konsistent 2.–3. Stelle; implizite Tools bei dünnen Falten schwächer (77).
  Synthese: docs/TOOL_SELECTION_MATRIX.md, docs/AMBITIOUS_PARTS.md, figures fig_e16_d4..d7.
- Bilder für Zahnrad/Kette/Pumpe/Filter jetzt als 2×7-Matrizen; Markdown-Dateien und
  PUBLICATION §4.13/NATURE_PAPER aktualisiert.

## F18 Weitere Referenzbauteile: E16 D8–D10 (alle 7 Tools)
- D8 Rohrbündel-Wärmetauscher, D9 Flanschkupplung, D10 Stehlager: alle 21 Tool×Bauteil-
  Kombinationen bestehen Basis und Variante (wasserdicht, 1 Körper, 100 % Probes, Bbox ≤0,02 mm,
  Volumenfehler 0,003–0,17 % gegen analytische Referenz). Sieger jeweils FreeCAD (97,8 / 97,0 /
  96,1), dahinter OpenSCAD und SolidCraft.

## F19 Gleichungsgetriebene Modellierung: E16 D11 Evolventenzahnrad (alle 7 Tools)
- D11 nutzt echte Evolventenflanken aus inv(α_r)=tan(α_r)−α_r; jedes Tool idiomatisch: BSpline-
  Flanken + Kopf-/Fußbögen in CadQuery/build123d/FreeCAD, natives gear.insert in SolidCraft,
  Polygon in OpenSCAD, implizites Feld mit derselben Gleichung in xyzcadrs. Alle 7 bestehen
  (Volumenfehler ≤0,06 %, Bbox ≤0,024 mm); FreeCAD 89,3 vor SolidCraft 88,1, xyzcadrs 85,5.
- **Lektion:** Tools nicht schwächer nutzen als sie sind. Eine naive periodische Spline durch 270
  Profilpunkte kostete in OCC 32–45 s und ~1,8 GB RAM (OOM-Guard-Kill bei 4 GB); die idiomatische
  BSpline-Konstruktion braucht 1,0 s/104 MB (FreeCAD) bzw. 2,0 s/325 MB (build123d).

## F20 Verrundungen und Fasen: E16 D12 Klemmplatte (alle 7 Tools)
- D12 (alle 12 Kanten R3, 5 Bohrungen mit 1,5-mm-Fasen, Variante R=4): native fillet/chamfer-
  Operationen in CadQuery/build123d/FreeCAD/SolidCraft, hull() aus 8 Kugeln + Kegel in OpenSCAD,
  exaktes Rounded-Box-SDF + analytischer Fasenradius in xyzcadrs. Alle 7 bestehen, Volumenfehler
  ≤0,05 % am analytischen Steiner-Volumen (23882,9 mm³); FreeCAD 95,8 (0,61 s), SolidCraft 88,2;
  OpenSCAD 79,3, weil hull() 15,0 s kostet (übrige 0,61–1,63 s).

## F21 Druckbarkeit je Schicht (N1, virtueller Slicer): E16 D4–D12
- Schichtanalyse (dz=0,2 mm, 63 STLs): D4/D5/D7/D11 stützenfrei; D12 nur Fasenauslauf (58–103 mm²,
  Brücke); D6 ~1 282 mm² und D10 ~504 mm² Brücken; **D8 (~2 518 mm²) und D9 (~1 455 mm²) echte
  Überhänge** (obere Rohrplatte bzw. oberer Flansch) → Stützen/Umorientierung nötig, obwohl
  `spec_ok` erfüllt ist. Auflage 1. Schicht 1 155–3 678 mm²; implizite Tools bis ~5 % kleiner.
- Proxy ohne G-Code/echten Slicer (CuraEngine/PrusaSlicer fehlen); Brücken-/Dünnwand-Schwellen
  (5 mm Radius, 1,0 mm) sind `[ANNAHME]`-Heuristiken → `docs/SLICER_VALIDATION.md`,
  `figures/fig_n1_slicer.png`.

## F22 Echte Mehrtteil-Baugruppen mit Kinematik (E17)
- Fünf komplette Baugruppen gebaut, platziert und per exaktem Booleschem Schnitt geprüft:
  A1 Schraubstock (13 Teile, 3 Zustände, 0 Interferenzen), A2 Schraubzwinge (8+2 Teile,
  3 Zustände), A3 zweistufiges Schrägzahnradgetriebe (23 Teile, 12 Phasen, i=5,093,
  ε_tot 2,11/2,15, Restkontakt ≤0,30 mm³), A4 Schaltgetriebe 2 Gänge + Leerlauf (25 Teile,
  6 Zustände, i=5,078/3,110), A5 CVT (12 Teile, 3 Stellungen, i=1,604/1,000/0,670,
  Riemenlänge 623,894 mm konstant). Mechanik-/Kinematikrechnungen (Selbsthemmung, η, Spannkraft,
  Übersetzungen, Riemenlängengleichung) dokumentiert.
- Baugruppen-Werkzeugvergleich (docs/ASSEMBLY_TOOLS.md): FreeCAD/CadQuery/build123d/SolidCraft
  mehrteilfähig (CadQuery/SolidCraft mit Constraint-/Gelenk-API), OpenSCAD nur STL-Import,
  xyzcadrs rendert mehrere getrennte Inseln in einem Feld nicht (zweite Box fehlte).
- OSHW-Pakete mit BOM.csv, Aufbauanleitung und CERN-OHL-S-2.0-Hinweis unter hardware/.

## F23 E17-Komponenten im 7-Tool-Vergleich (E18)
- Vier E17-Komponenten (Schraubstockkörper, Schrägzahnrad z17, Schienenprofil, CVT-Kegelscheibe)
  in allen 7 Tools gebaut: 28/28 Läufe exit 0, wasserdicht, 1 Körper; 27/28 voll
  spezifikationskonform (Proben 100 %, Bbox ≤ 1 mm, Volumen in Toleranz).
- Einzige Einschränkung: SolidCraft beim Schrägzahnrad (◐ 53,9 P.; natives gear.insert = Stirnrad
  um Z, keine Helix-/Achsparameter; Vol.err 1,85 %, Bbox-Abweichung 23,2 mm).
- Mittelwerte (100-P.-Rubrik): FreeCAD 95,8 · OpenSCAD 89,9 · build123d 87,5 · xyzcadrs 87,2 ·
  xyzcadrs+fuzzy 87,0 · CadQuery 86,9 · SolidCraft 84,0. Schnellstes CSG-Tool FreeCAD
  (0,20–0,61 s), schnellstes Mittel SolidCraft (0,51 s); CadQuery/build123d exakte B-Rep-Referenz
  mit 305–543 MB RAM; xyzcadrs baut das Evolventen-Schrägzahnrad als Analytisches Feld in 1,0 s
  (Vol.err 0,025 %); OpenSCAD exakt via linear_extrude(twist=…) mit Twist-Phasenkompensation.
- Doku: docs/E18_E17_TOOL_MATRIX.md, Daten: experiments/results/e18_e17_matrix.json.

## F24 Parametrische E17-Baugruppen-Varianten und Wartbarkeit (E19)
- Alle fünf Baugruppen-Module auf Ein-Quelle-Parameter refaktoriert (DEFAULTS/PARAMS,
  ASM_<MECH>_PARAMS, ASM_VARIANT_SUFFIX, part_sources(), constraints()); Nominalergebnisse
  numerisch identisch zur Baseline.
- E19: fünf Varianten neu gebaut + exakt interferenzgeprüft, alle PASS mit 0 Fehlern:
  Schraubstock XL (200 mm, Öffnung 80 mm, 13 Teile/3 Zustände), Zwinge 25-mm-Raster (10/3),
  Schaltgetriebe 17/35·19/33·25/27 (25/6, i1=3,576, i2=2,224), CVT a=200 mm (12/3),
  Getriebe β=10° mit B=20/18 mm (23/6, ε_tot 2,12/2,11).
- Drei Fehler durch Parametrisierung aufgedeckt: Spindelspitze im XL-Rohr (3 mm), ε_tot<2 bei
  β=10°/B=18, Vorzeichenfehler im ratio_ok-Check des Getriebes; constraints() erweitert, Check
  korrigiert.
- Wartbarkeit: Literal-Duplikation asm_* 512→302 (−41 %), Doc-Quote 32–100 % (vorher 0–18 %),
  LOC +61…+124, MI 21–31 (Grade A; Metrik-Effekt der Generatoren). Doku:
  docs/E19_PARAM_VARIANTS.md, docs/MAINTAINABILITY.md, Daten:
  experiments/results/e19_param_variants.json.

## F25 Kompletter Schraubstock in allen 7 Tools (E20)
- Alle 13 Teile des E17-A1-Schraubstocks (voller Detailgrad: V-Nuten, Senkbohrungen, Bunde,
  Endknäufe, alle Bohrungen) in allen 7 Tools gebaut: 91/91 Teileläufe spezifikationskonform
  (wasserdicht, 1 Körper, Proben 100 %, Volumen in Toleranz, Bbox ≤ 1 mm).
- Baugruppenprüfung (asm_vise-Posen, 3 Zustände, exakter Boolescher Schnitt): 5/7 Tools PASS mit
  0 Interferenzen (OpenSCAD, CadQuery, build123d, FreeCAD, SolidCraft); xyzcadrs und
  xyzcadrs+fuzzyometry FAIL mit 0,39 mm³ Überlappung grundkoerper|mutter — 0,15-mm-Spalt vs.
  implizite Auflösung 0,35/0,15 mm; feinere Auflösung (0,2/0,1) → 12 s/1,6 GB und OOM der
  Baugruppenprüfung in der 4-GB-Session, zurückgenommen.
- Punkte Ø (13 Teile): FreeCAD 98,7 · OpenSCAD 94,2 · SolidCraft 90,9 · build123d 86,7 ·
  CadQuery 86,3 · xyzcadrs 85,3 · xyzcadrs+fuzzy 85,1; Zeiten 3,7–20,9 s gesamt, RAM 76–640 MB,
  LOC 83–211. SolidCraft baut die Spannbacke als XZ-Skizze mit solid.extrude.
- Doku: docs/E20_VISE_ALL_TOOLS.md; Generator experiments/e20_vise_all_tools.py, Daten
  experiments/results/e20_vise_all_tools{,_summary}.json.

## Limitationen (eigene Einordnung)
- Kleine Stichprobe (42 Zellen, 3 Aufgaben, je 1 Lauf außer E8), zwei Modelle, ein Temperatur-
  Default; keine physischen Drucktests, kein Slicer; Probes sind handgewählte Punkte, keine
  vollständige Metrologie; LLM-Reviews/Judges sind selbst unsicher; Cheatsheet-Fehler und
  Token-Budget-Rescue sind dokumentiert, aber die v2-Reruns ändern die Stichprobe; Tasks sind
  synthetisch und nicht aus realen OSH-Projekten abgeleitet; Generalisierung auf andere Modelle/
  Tools/Aufgaben nicht belegt.
