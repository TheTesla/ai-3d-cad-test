# Goal Log

Long-running goal: Erforschung KI-generierter 3D-Konstruktionen fuer 3D-Druck und Open Source Hardware.

## Goal Checkpoint 01 — 2026-12-21T11:25:20+01:00
**Phase:** Phase 0: Projektaufbau

Ausgangslage geklärt: zwei Modelle (glm-5.3-flash, deepseek-v4.1-flash-1214) über http://127.0.0.1:4000/v1 erreichbar; 7 Tool-Varianten + Legacy installiert (Python-Pakete); OpenSCAD AppImage läuft; FreeCAD-Installation läuft noch. AGENTS.md eingefroren, Strategie/Kritik/Plan/Rollen/Metriken/Hypothesen geschrieben. Nächster Schritt: FreeCAD-Status prüfen, Cheatsheets verifizieren, Harness bauen.

## Goal Checkpoint 02 — 2026-12-21T11:30:31+01:00
**Phase:** Phase 1: Tools, Tasks, Validator

Alle 7 Tool-Varianten headless verifiziert (OpenSCAD AppImage 2021.01, CadQuery 2.8.0, build123d 0.15.0, FreeCAD 1.1.3, SolidCraft 0.68.0, xyzcadrs 0.4.1, xyzcadrs+fuzzyometry 0.0.11). Referenzimplementierungen T1 in 6 Tools + T2/T3 in CadQuery bestehen alle Probes (22/22, 33/33, 17/17), Bbox exakt, wasserdicht, druckbar. Dabei zwei echte Fallstricke entdeckt und korrigiert: (1) fuzzyometry fz_and_chamfer ist AND/Subtraktion, fz_or_chamfer ist OR/Vereinigung, r>0 nötig; ursprünglicher Cheatsheet-Text war falsch; (2) trimesh braucht rtree/embreex für contains/Ray-Casts. Validator-Metriken (Probes, Overhang, Wanddicke via Ray-Cast, OSHW-Precheck) funktionieren. Nächster Schritt: E1-Harness + Einzeltest, dann Matrix.

## Goal Checkpoint 03 — 2026-12-21T11:31:26+01:00
**Phase:** Phase 1b: OOM-Prozess + Skill

Auftrag OOM-Prävention umgesetzt: (1) experiments/oom_guard.py mit Prozessgruppen-Watchdog, RSS-Summe über gesamten Prozessbaum, Per-Job-Cap 3200 MB, oom_score_adj=800, Timeout-Kill, Temp-Datei-Logs, Thread-Caps OMP/OPENBLAS/MKL/NUMBA/MALLOC_ARENA_MAX; (2) in harness.run_tool integriert (jeder CAD-Build); (3) Fail-Test verifiziert: hog.py mit 50-MB-Blöcken wird bei Cap 150 MB mit Peak 209 MB, Exitcode -9, oom_guard_killed=true getötet; (4) docs/OOM_PROCESS.md + Skill oom-safe-jobs (devops) mit Regeln, Pitfalls (kein RLIMIT_AS, free irreführend, Kindprozesse zählen, Pipes vermeiden) und Skript. Session 3001: SLURM_MEM_PER_NODE=17425 MB, 5 Kerne, 17 GB; Batch mit max 2 Workern. Nächster Schritt: E1-Harness + Einzellauf.

## Goal Checkpoint 04 — 2026-12-21T11:39:19+01:00
**Phase:** Phase 2: E1 Baseline + Token-Budget-Befund

E1 (42 Zellen) abgeschlossen: spec_ok 29/42 (69%). Großer Modellunterschied: DeepSeek 19/21, GLM 10/21 bei identischem Budget/Cheatsheet. Tool-Effekt: OpenSCAD 5/6, CadQuery 5/6, FreeCAD 5/6, build123d 4/6, SolidCraft 4/6, xyzcadrs 4/6, xyzcadrs+fuzzyometry 2/6. 5 DeepSeek-Zellen verbrauchten 8192 Completion-Tokens komplett im Reasoning -> leerer Content; mit max_tokens=32768 wiederholt, alle 5 dann spec+functional ok. Methodische Erkenntnis: Reasoning-Budget ist Konfundierung; max_tokens muss Modell-Reasoning abdecken, Truncation-Rate separat berichten. Fehlermuster: Einzelprobe-Fehler (Ringaußenradius, Lochpositionen), Koordinaten-/Rotationsfehler (FreeCAD y-Spiegelung, build123d translate im Builder, Sketch-Zentrierung), API-Halluzination (SolidCraft d.combine statt d.cmd.solid.combine), fuzzyometry AND/OR-Verwechslung (Modell-Prior schlägt Cheatsheet). Nächster Schritt: E2 Reparatur-Loop läuft; parallel E3/E4/E5/E6/E7/E8 vorbereiten.

## Goal Checkpoint 05 — 2026-12-21T11:44:00+01:00
**Phase:** Phase 2b: Cheatsheet-Fehler entdeckt (fuzzyometry)

Selbstaudit entdeckt eigenen Dokumentationsfehler: Im fuzzyometry-Cheatsheet stand anfangs 'max(a,b) für Union' (falsch bei SDF-Konvention negativ=innen; korrekt ist min(a,b), max=Intersection, max(body,-hole)=Subtraktion). Die E1-Probes (Bbox/Volumen) haben das aufgedeckt: GLM/DeepSeek-Fuzzyometry-Zellen, die max(plate,ring) nutzten, ergaben nur 10.7x16x1 mm statt 40x30x33. Konsequenz: Cheatsheet korrigiert; Fuzzyometry-E1-Zellen (6) und abhängige E2-Fuzzy-Zellen werden mit v2 wiederholt; alte Läufe bleiben als Evidenz für 'Doku-Fehler wirkt wie Modellfehler' dokumentiert. Lehre: Cheatsheets müssen semantisch per Referenz-Probes validiert werden, nicht nur syntaktisch (Smoke-Test).

## Goal Checkpoint 06 — 2026-12-21T11:46:17+01:00
**Phase:** Phase 2c: E3 Ergebnis + laufende E4/E5

E3 (ohne Cheatsheet, T1, solidcraft/xyzcadrs/fuzzyometry x 2 Modelle): 0/6 build/spec_ok – alle sechs Läufe scheitern an API-Halluzinationen (AttributeError/NameError), Runtime oder Parse; mit Cheatsheet waren dieselben Tools teils erfolgreich. Starker Beleg für H3 (Dokumentations-Grounding), aber Konfundierung durch Cheatsheet-Fehler bei fuzzyometry wird per v2-Rerun bereinigt. E4 Rolle-Pipeline läuft (erste Ergebnisse: DeepSeek-Pipeline erfolgreich, GLM teils spec/runtime-Fehler; Tokenkosten deutlich höher, z. B. 32k bei DeepSeek-T1-OpenSCAD). E5 Reviewer-Audit zeigt erste Fehlklassifikationen: DeepSeek code_only stuft saubere T1-Referenz als fail ein (konservativ), GLM ohne Metriken ebenso bei T2; mit Metriken korrekt pass. Das stützt H6 (Evidenz verbessert Kalibrierung) und zeigt Overcaution ohne Evidenz.

## Goal Checkpoint 07 — 2026-12-21T11:48:30+01:00
**Phase:** Phase 3: E4 abgeschlossen, E1v2/E5/E8 laufen

E4 Rolle-Pipeline (12 Zellen, 2 Tools x 3 Aufgaben x 2 Modelle) fertig: GLM 6/6? (Details nach Analyse), DeepSeek 6/6 spec+func; Tokenkosten 7.7k–32k pro Zelle, deutlich über E1 (2.5–5.7k Median). Reviewer- und OSH-Auditor-Rollen liefern JSON; erste Reviews zeigten teils falsche Fails (z. B. GLM T2 OpenSCAD spec_volume trotz Pipeline). E1v2 fuzzyometry: DeepSeek besteht T1/T2 mit korrigiertem Cheatsheet (vorher bbox-Fail), GLM scheitert weiter an Probes/Volumen – Cheatsheet-Fehler erklärte einen Teil, nicht alle Fuzzy-Fehler. E5 Reviewer-Audit sequenziell langsam, E8 Repeats gestartet.

## Goal Checkpoint 08 — 2026-12-21T12:09:05+01:00
**Phase:** Phase 4: E5/E6/E9 + Red-Team-Kritik

E5: 8 Defekte + 2 saubere Referenzen; beide Modelle erkennen 6/6 Defekte, ohne Metriken je 1 False Positive, mit Rohmetriken 8/8 korrekt – aber n=8, nur 2 Negative, daher explorativ. E6: 6 Artefakte; DeepSeek 4/6→6/6 mit Metriken, GLM 5/6→4/6 trotz Konfidenz 75→89; Evidenz hilft modellabhängig. E9: 2/4 druckbar (beide DeepSeek), alle 4 Doku-Score 8/8; DeepSeek-OpenSCAD brauchte 65536 Tokens (32k truncation); Judge-Divergenz bei GLM-Entwürfen (GLM-Judge hoch, DeepSeek-Judge niedrig), konfundiert mit objektiver Qualität. R6-Critic eingeholt; Kernkritik: Rescue-/Cheatsheet-Konfundierung, E2 nicht signifikant, E5/E6/E9 zu klein, Probes handgewählt, E4-Vergleich unfair. Reaktionen: Drei-Regel-Sensitivitätstabelle (14/21 vs 10/21 streng; 17/21 vs 10/21 v2; 20/21 vs 10/21 primär), E2 als Richtungshinweis relabelt, E4 gegen E2 (11/12 vs 10/12), OSH-Score als Doku-Compliance relabelt.

## Goal Checkpoint 09 — 2026-12-21T12:09:05+01:00
**Phase:** Phase 5: Statistische Schärfung

E2-p=0,0625 ausdrücklich nicht signifikant; 5 Build-Regressionen baubar→syntax dokumentiert; 9/12 non-spec-Zellen haben probe_acc>=0,88 (meist 21/22) → Binärmetrik sensitiv, aber Fehlerbeispiele im Code verifiziert. E3-Wilson-KI 0–46% ergänzt; Temperatur-Effekt auf 'nicht nachweisbar bei n=3' abgeschwächt; E7 LOC/Trivialität/legacy-724MB-RSS korrigiert. Alle Claims mit [EIGENE ERKENNTNIS]/[RECHERCHE]/[ANNAHME] markiert.

## Goal Checkpoint 10 — 2026-12-21T12:09:05+01:00
**Phase:** Phase 6: Publikation + Literatur

PUBLICATION.md (≈56 KB) und PUBLICATION.html erzeugt; 10 Abschnitte inkl. Strategie, Kritik/C1-C12, Methoden, E1-E9, Hypothesentabelle, Red-Team-Antworten, Empfehlungen, Limitationen/Nachhaken, Conclusion, verifiziertes Verzeichnis. 37 Quellen zitiert, 37 bekannt, 25 arXiv-IDs per API nachgeprüft (keine Abweichung), 0 fehlende/unbenutzte Schlüssel; References per arXiv/OpenAlex/HTTP geprüft. CONCLUSION.md separat.

## Goal Checkpoint 11 — 2026-12-21T12:09:05+01:00
**Phase:** Phase 7: Integritätscheck

verify_publication.py: alle 37 Zitate aufgelöst, arXiv-Recheck 25/25 ok, Artefakte vorhanden, 147 Run-Zeilen (E1 53 inkl. Rescues/v2, E2 48, E3 6, E4 12, E8 24, E9 4). HTML baut. Größte offene Punkte: physischer Druck/Slicer, E10 Organik, kontrollierter E3-A/B, größere E5/E6/E9-Stichproben, Pipeline ohne Reviewer, reale OSH-Projekte.

## Goal Checkpoint 12 — 2026-12-21T12:09:05+01:00
**Phase:** Phase 8: Abschluss

Alle Experimente, Analysen, Skill oom-safe-jobs, AGENTS.md (eingefroren), Rollen, Cheatsheets, Rohdaten, Publikation und Conclusion liegen unter ~/ai-cad-lab. Keine laufenden Batch-Prozesse; Session 3001 (nicht von mir gestartet) unangetastet. Nächster Schritt nur auf Nutzerwunsch: Slicer-/Druckvalidierung oder größere Replikation.

## Goal Checkpoint 13 — 2026-12-21T14:10:28+01:00
**Phase:** Phase 9: Visuelle Auswertung + Kriterienkritik

Vergleichsbilder aus echten STL-Dateien (E1 T1-T3, E2 vorher/nachher, E9) automatisch mit deterministischen Kennzahlen gerendert (experiments/render_figures.py, VTK unter Xvfb, gleiche Kamera je Aufgabe). docs/VISUAL_ANALYSIS.md ergänzt; Kritik an Kriterien dokumentiert: OSH-Score geometrie-blind, probe_acc als Kontinuum, E2 nicht signifikant, Schwellen-Doku-Fehler (Overhang 0,25 vs. 0,30) korrigiert. Alle 7 Tools in den E1-Bildern; E2 zeigt nur die 5 verbesserten Zellen (nicht als Tool-Vergleich gemeint).

## Goal Checkpoint 14 — 2026-12-21T14:10:28+01:00
**Phase:** Phase 10: E11 komplexe Werkstücke (3 Disziplinen x 7 Tools)

Drei komplexere Referenzwerkstücke in allen 7 Tools parametrisch implementiert (D1 Lagerbock, D2 Gehäuse mit Kühlrippen/Bossen/Schlitzen, D3 organischer Griff aus 18 Kugeln/SDF-Blends), je 2 Basis-Builds + Variante = 63 Builds in gpu run -g 0. Bugfixes im Benchmark: unvollständige Kugel in CadQuery (angleDegrees), Probe-Fehler D1, Slot-y-Bereich D2, Mesh-Reparatur (OCC-Seam-Degenerate, Marching-Cubes-Sliver/Loecher, nicht-manifold-Finnen) mit Flags. Ergebnis: alle 21 Kombinationen spec_ok; 100-Punkte-Rubrik (Genauigkeit 40, Zeit 15, RAM 10, Parametrik 15, LOC 10, Mesh 10). Sieger: FreeCAD D1 (98,6) und D2 (97,2), xyzcadrs D3 (88,9); glätteste Organik xyzcadrs+fuzzy (0,7% Kanten >45°, +3,3% Volumen). OpenSCAD in D3 66,8 s -> langsamstes Tool.

## Goal Checkpoint 15 — 2026-12-21T14:10:28+01:00
**Phase:** Phase 11: E11-Analyse, Bilder und Publikation

experiments/analyze_complex.py erzeugt docs/COMPLEX_BENCHMARK.md + complex_summary.json; experiments/render_complex_figures.py erzeugt 3x7-STL-Matrix und Punkte-Matrix (visual geprüft). Publikation um Abschnitt 4.11 (Tabellen, Abb. 6-7, Tool-Wahl je Disziplin, alle 7 Tools), Empfehlung 10, Abstract-Satz und Anhang ergänzt; HTML neu gebaut; verify_publication.py ok (7 Bilder, 37 Quellen). Zwischencommits e95c2ae, 29c4463, ae5fe52, 57053a5 gepusht. Nächster Schritt: E12 prüfen, ob LLMs die komplexe D1-Aufgabe in allen 7 Tools lösen können (Brücke zwischen E1 und E11).

## Goal Checkpoint 16 — 2026-12-21T14:15:13+01:00
**Phase:** Phase 12: E12 LLM auf komplexem D1-Lagerbock

E12: Beide Modelle lösten die komplexe D1-Aufgabe in allen 7 Tools je einmal (Single-Shot, T=0,2, max_tokens 32768, Cheatsheet). GLM 7/7, DeepSeek 6/7; GLM Median 2170 Tokens/2,4 s, DeepSeek 6483/17,3 s. Einziger Fehler: DeepSeek/OpenSCAD erzeugt doppeltes Top-Level-union() (ungeschnitten) + difference()-Kopie -> Bohrungen wieder zugedeckt, Volumen +23,1%, 10/14 Probes (spec_volume). Dokumentiert in docs/COMPLEX_LLM.md, Figur fig_e12_llm_d1.png, Publikation Abschnitt 4.12 + Abstract/Limitationen/Anhang, FINDINGS F13-F15, CONCLUSION; verify_publication ok (8 Bilder). Zwischencommit bf564bc gepusht.

## Goal Checkpoint 17 — 2026-12-21T14:41:09+01:00
**Phase:** Goal-Zyklus 17: E12 auf organischem D3-Griff (alle 7 Tools)

E12 für D3 erweitert (Kugelketten-Griff): 14 Zellen generiert/gebaut/validiert. Ergebnis: GLM 5/7, DeepSeek 6/7 (zusammen je 12/14 über D1+D3). Fehler: GLM/OpenSCAD syntax, GLM/CadQuery mesh (2 Körper, 11,9% Volumen), GLM/xyzcadrs+fuzzy runtime; sonst ok. Figur fig_e12_llm_d3.png, docs/COMPLEX_LLM.md aktualisiert (D1+D3+Gesamt).

## Goal Checkpoint 18 — 2026-12-21T14:42:19+01:00
**Phase:** Goal-Zyklus 18: E16 anspruchsvolles Bauteil — Getriebe/Zahnrad (alle 7 Tools)

E16 D4 Stirnzahnrad (vereinfachte Stufenzähne, N=17, Modul 2,5, Nabe, Passfeder-Nut, 6 Leichtbaulöcher; Variante N=19) identisch in allen 7 Tools implementiert, je 2 Basis-Builds + Variante validiert (wasserdicht, 1 Körper, Bbox ±1,5, Volumen ±5%, 10 Probes). Alle 7 bestehen Basis und Variante. Punkte: OpenSCAD 90,8 (#1, 2,6 s, 70 MB), FreeCAD 89,3, xyzcadrs 88,0, xyzcadrs+fuzzy 87,9, SolidCraft 85,9, build123d 81,2, CadQuery 81,0. Bugfix SolidCraft circular pattern/combine. Figur fig_e16_d4_zahnrad.png, docs/AMBITIOUS_PARTS.md.

## Goal Checkpoint 19 — 2026-12-21T14:42:48+01:00
**Phase:** Goal-Zyklus 19: Nature-Stil-Manuskript (Forschungsfrage, Erkenntnis, Conclusion)

Neues Manuskript publication/NATURE_PAPER.md/.html (englisch, Nature-Stil) mit klarer Forschungsfrage (Modell vs. CAD-Kernel vs. Evaluationsprotokoll vs. Disziplin), strukturierter Abstract, Hypothesen H1-H4, Ergebnissen (E1/E2/E3/E4/E5/E6/E9/E11/E12/E16), Diskussion, Conclusion, Methods, Limitations und verifizierter Referenzliste. Enthält neue E16-Zahnrad-Ergebnisse (alle 7 Tools bestehen; OpenSCAD 90,8 P.).

## Goal Checkpoint 20 — 2026-12-21T14:42:58+01:00
**Phase:** Goal-Zyklus 20: Integration E16/Nature-Paper in Publikation

PUBLICATION.md §4.13 (E16 Zahnrad), FINDINGS F16, README/Nature-Link ergänzt; HTML neu gebaut; verify_publication ok.

## Goal Checkpoint 21 — 2026-12-21T14:43:12+01:00
**Phase:** Goal-Zyklus 21: Korrektur Integration E16/Nature-Link

PUBLICATION.md §4.13 + FINDINGS F16 + README/Nature-Link nach korrigiertem Textanker eingefügt; HTML neu gebaut; verify_publication geprüft.

## Goal Checkpoint 22 — 2026-12-21T14:43:20+01:00
**Phase:** Goal-Zyklus 22: Sensitivitätsanalyse der E11-Punktebewertung

Leave-one-criterion-out für alle drei Disziplinen: Sieger bleiben überwiegend stabil; Abhängigkeiten (Zeit/RAM für FreeCAD, LOC für OpenSCAD, Mesh für xyzcadrs) dokumentiert in docs/SCORING_SENSITIVITY.md.

## Goal Checkpoint 23 — 2026-12-21T14:43:26+01:00
**Phase:** Goal-Zyklus 23: Schwellen-Sensitivität der E1-Ergebnisse

spec_ok der 42 Primärzellen unter variierten Volumen-/Bbox-/Probe-Schwellen neu berechnet; Modellrichtung DeepSeek>GLM bleibt stabil, absolute Quoten variieren; docs/E1_SENSITIVITY.md.

## Goal Checkpoint 24 — 2026-12-21T14:43:31+01:00
**Phase:** Goal-Zyklus 24: Dialogprotokoll aktualisiert

docs/DIALOG.md um E12-D3, E16-Getriebe, Nature-Manuskript und Sensitivitätsanalysen im Arbeitsstand ergänzt (weiterhin ohne Code/Tool-Logs).

## Goal Checkpoint 25 — 2026-12-21T14:43:35+01:00
**Phase:** Goal-Zyklus 25: Finaler QA und README-Aktualisierung

README um E16/Sensitivitäts-/Dialog-Artefakte und Kommandos ergänzt; alle neuen Skripte kompilieren; verify_publication ok (37 Quellen, 147 Runs, 26 Goal-Checkpoints danach).

## Goal Checkpoint 26 — 2026-12-21T14:43:39+01:00
**Phase:** Goal-Zyklus 26: Abschluss der 10-Zyklen-Runde

10 Goal-Zyklen (17–26) abgeschlossen: E12-D3 LLM-Organik, E16 Getriebe-Zahnrad in allen 7 Tools, Nature-Stil-Manuskript, Integration in Publikation/FINDINGS/README, Scoring- und E1-Schwellen-Sensitivität, Dialogprotokoll. Arbeitsbaum sauber; alle Commits gepusht (main). Nächste optionale Schritte: weitere anspruchsvolle Bauteile (Wärmetauscher, Pumpe, Kettenrad) nach demselben Muster, physische/Slicer-Validierung.

## Goal Checkpoint 27 — 2026-12-21T15:07:15+01:00
**Phase:** Goal-Zyklus 27: E16 D5 Kreiselpumpe-Laufrad (alle 7 Tools)

D5 Pumpenlaufrad (Rückenscheibe Ø70×4, Nabe Ø20×18, 6 radiale Schaufeln, 6 Ausgleichsbohrungen; Variante kürzere Schaufeln) in allen 7 Tools gebaut/validiert; alle spezifikationskonform; Punkte FreeCAD 96,6, OpenSCAD 89,3, SolidCraft 86,2, CadQuery/build123d ~78, xyzcadrs/fuzzy ~78. Figur fig_e16_d5_pumpe.png, docs/AMBITIOUS_PARTS.md.

## Goal Checkpoint 28 — 2026-12-21T15:07:15+01:00
**Phase:** Goal-Zyklus 28: E16 D6 Faltenfilter (alle 7 Tools)

D6 Filtereinsatz (Innenrohr Ø24/20×40, 24 Faltenplatten, Endkappen Ø56×4; Variante Höhe 50) in allen 7 Tools; anfänglicher Implicit-Feld-Bug (invertierte Rendierung) korrigiert (Early-return-Feld); alle 7 spezifikationskonform; Punkte OpenSCAD 92,5, SolidCraft 91,4, FreeCAD 88,1, build123d 82,7, CadQuery 80,6, xyzcadrs 77,0, fuzzy 76,9.

## Goal Checkpoint 29 — 2026-12-21T15:07:15+01:00
**Phase:** Goal-Zyklus 29: E16 D7 Kettenrad/Kettentrieb (alle 7 Tools)

D7 Kettenrad (12 grobe Zähne, Nabe Ø28×22, Bohrung Ø12 mit Nut, 6 Leichtbaulöcher; Variante 13 Zähne) aus der Zahnrad-Generatorvorlage parametrisiert und in allen 7 Tools validiert; alle bestehen; Punkte FreeCAD 93,5, OpenSCAD 91,8, SolidCraft 89,3, xyzcadrs 88,0, fuzzy 87,9, build123d 83,1, CadQuery 82,8.

## Goal Checkpoint 30 — 2026-12-21T15:07:15+01:00
**Phase:** Goal-Zyklus 30: Bilder + MD-Update für komplexe Lösungen

Fehlende Vergleichsbilder erzeugt: fig_e16_d5_pumpe.png, fig_e16_d6_filter.png, fig_e16_d7_kettenrad.png (2×7-Matrizen Basis+Variante; fig_e16_d4_zahnrad.png bestand bereits); docs/AMBITIOUS_PARTS.md um Bild-Links erweitert; PUBLICATION.md §4.13 mit Abb. 9–12 und Ergebnissen D5–D7 ergänzt; README/HTML aktualisiert; verify_publication ok (12 Bilder).

## Goal Checkpoint 31 — 2026-12-21T15:07:29+01:00
**Phase:** Goal-Zyklus 31: Nature-Paper um D5–D7 erweitert

NATURE_PAPER.md/.html um Abschnitt 'Further ambitious workpieces' (Pumpe, Filter, Kettenrad; alle 21 Kombinationen spec_ok; Sieger FreeCAD/OpenSCAD) ergänzt.

## Goal Checkpoint 32 — 2026-12-21T15:07:29+01:00
**Phase:** Goal-Zyklus 32: Tool-Auswahlmatrix erstellt

docs/TOOL_SELECTION_MATRIX.md: optimale Tools je Disziplin (Mechanik/Elektronik/Organik/Getriebe/Pumpe/Filter/Kette) aus E11+E16, inkl. Kurzempfehlung.

## Goal Checkpoint 33 — 2026-12-21T15:07:36+01:00
**Phase:** Goal-Zyklus 33: FINDINGS/CONCLUSION/DIALOG um D5–D7 ergänzt

FINDINGS F17, CONCLUSION-Absatz, DIALOG-Nachtrag und README-Verweis auf TOOL_SELECTION_MATRIX ergänzt.

## Goal Checkpoint 34 — 2026-12-21T15:07:36+01:00
**Phase:** Goal-Zyklus 34: Markdown-/Bild-Konsistenz und QA

Markdown-Dateien aktualisiert (AMBITIOUS_PARTS mit Bild-Links, PUBLICATION Abb. 9–12, README, FINDINGS, CONCLUSION, DIALOG); verify_publication ok; HTML neu gebaut.

## Goal Checkpoint 35 — 2026-12-21T15:07:40+01:00
**Phase:** Goal-Zyklus 35: Link-/Bild-Konsistenzprüfung

Alle Markdown-Bildlinks in publication/*.md, docs/*.md und README.md geprüft: keine fehlenden Dateien; E16-Bilder D4–D7 vorhanden und eingebunden.

## Goal Checkpoint 36 — 2026-12-21T15:07:40+01:00
**Phase:** Goal-Zyklus 36: Abschluss 10-Zyklen-Runde (27–36), Gesamtstand

10 Zyklen 27–36 abgeschlossen: D5 Pumpe, D6 Faltenfilter, D7 Kettenrad in allen 7 Tools; alle 14 Bilder-Links (inkl. fig_e16_d4..d7) valide; Tool-Auswahlmatrix, Nature-Paper, FINDINGS/CONCLUSION/DIALOG/README und HTML aktualisiert; alle Commits gepusht; Arbeitsbaum sauber.

## Goal Checkpoint 37 — 2026-12-21T15:26:11+01:00
**Phase:** Goal-Zyklus 37: E16 Teil 3 — neue Bauteile D8 Wärmetauscher, D9 Flanschkupplung, D10 Lagerbock definiert

experiments/ambitious_benchmark3.py mit drei neuen anspruchsvollen Werkstücken (Rohrbündel-Wärmetauscher, Flanschkupplung, Stehlager) für alle 7 Tools angelegt: analytische Referenzvolumina (D8 43971/46346 mm³, D9 30227/33150 mm³, D10 34459/36123 mm³), Bbox, 11–12 Solid/Void-Probes, je eine parametrische Variante (H 60→72, L 20→28, Achshöhe 30→34). Nächster Schritt: Builds und Validierung aller 21 Tool×Bauteil-Kombinationen.

## Goal Checkpoint 38 — 2026-12-21T15:37:21+01:00
**Phase:** Goal-Zyklus 38: E16 D8–D10 in allen 7 Tools gebaut und validiert

D8 Wärmetauscher, D9 Flanschkupplung, D10 Lagerbock: alle 21 Tool×Bauteil-Kombinationen bauen wasserdicht, 1 Körper, alle Probes 100 %, Bbox <0,02 mm, Volumenfehler 0,003–0,17 % (analytic. Referenz); Varianten bestehen (Volumenfehler bis 1,9 %). Zwei anfängliche Probe-Fehler (je 11/12 bei allen Tools) waren Spec-Fehler (Punkt in Flanschscheibe bzw. im Montageloch) und wurden korrigiert. Punktsieger: D8 FreeCAD 97,8, D9 FreeCAD 97,0, D10 FreeCAD 96,1.

## Goal Checkpoint 39 — 2026-12-21T15:37:21+01:00
**Phase:** Goal-Zyklus 39: D11 Evolventenzahnrad mit echter Evolventengleichung — idiomatische Modellierung je Tool

Auf Anregung: keine Stufenzähne mehr, sondern die Evolventengleichung inv(α_r)=tan(α_r)−α_r, φ(r)=π/(2N)+inv(α)−inv(acos(r_b/r)); jedes Tool reizt seine Kurvenfähigkeit aus: CadQuery Edge.makeSpline, build123d Edge.make_spline, FreeCAD Part.BSplineCurve + ArcOfCircle (pro Flanke, 8 Punkte), SolidCraft natives gear.insert (module/teeth/pressure_angle), OpenSCAD polygon(), xyzcadrs implizites Feld mit derselben inv()-Formel. Befund: eine naive periodische Spline durch alle 270 Polygonpunkte kostete in FreeCAD/build123d 32–45 s und 1,8 GB RAM (OOM-Guard-Kill); die idiomatische Konstruktion mit Flanken-BSplines + echten Bögen braucht 1,0 s/104 MB (FreeCAD) bzw. 2,0 s (build123d).

## Goal Checkpoint 40 — 2026-12-21T15:37:21+01:00
**Phase:** Goal-Zyklus 40: D11 validiert — alle 7 Tools bestehen, FreeCAD führt

D11 (M=3, N=15, α=20°, Breite 12, Nabe, Bohrung mit Nut, 6 Leichtbaulöcher; Variante N=17): alle 7 Tools wasserdicht, 1 Körper, 100 % Probes, Bbox-Fehler ≤0,024 mm, Volumenfehler ≤0,06 %; alle Varianten bestehen. Punkte: FreeCAD 89,3 vor SolidCraft 88,1, xyzcadrs 85,5, fuzzy 85,2, OpenSCAD 83,8, build123d 78,0, CadQuery 76,6.

## Goal Checkpoint 41 — 2026-12-21T15:38:45+01:00
**Phase:** Goal-Zyklus 41: Analyse/Scoring um D8–D11 erweitert, AMBITIOUS_PARTS.md regeneriert

analyze_ambitious.py um benchmark3/4 erweitert (PARTS_ALL, FIGMAP, RES_FILES); docs/AMBITIOUS_PARTS.md enthält nun 8 Werkstücke D4–D11 mit Ranglisten. Punktsieger D8–D10 jeweils FreeCAD (97,8/97,0/96,1), D11 FreeCAD 89,3 vor SolidCraft 88,1. Zusätzlich Render-Skript korrigiert: Variantenzeile zeigt keine Basis-Probes mehr (Varianten werden per Bbox/Volumen/Wasserdichtigkeit/1-Körper validiert), sondern Vol/Bbox/wasserdicht.

## Goal Checkpoint 42 — 2026-12-21T15:42:23+01:00
**Phase:** Goal-Zyklus 42: Alle E16-Bilder (D4–D11) neu gerendert, Variantenzeile korrigiert und visuell geprüft

Render-Pipeline: Variantenzeile zeigt Vol/Bbox/wasserdicht statt Basis-Probes (Varianten prüfen keine Basiskoordinaten). Alle 8 D4–D11-Figuren neu erzeugt; vision_analyze: Titel/Untertitel/Rubrik/Zeilenlabels vollständig, 14/14 Zellen intakt, echte Evolventenverzahnung bei D11 sichtbar, keine Überlappung.

## Goal Checkpoint 43 — 2026-12-21T15:42:23+01:00
**Phase:** Goal-Zyklus 43: D12 Verrundete Klemmplatte mit Fasen — alle 7 Tools, exakte analytische Volumina

D12 (60×40×12, alle 12 Außenkanten R3, Zentralbohrung Ø16 + 4×Ø6 mit 1,5-mm-Fasen; Variante R=4): in allen 7 Tools idiomatisch gebaut — CadQuery .edges().fillet/.edges('%CIRCLE').chamfer, build123d fillet/chamfer, FreeCAD makeFillet/makeChamfer, SolidCraft solid.fillet/solid.chamfer, OpenSCAD hull() aus 8 Kugeln + Kegelschnitte, xyzcadrs exaktes Rounded-Box-SDF + analytischer Fasenradius. Alle 21 Kombinationen: wasserdicht, 1 Körper, 100 % Probes, Volumenfehler ≤0,05 % am analytischen Steiner-Referenzvolumen (23882,9 mm³; Variante 23259,4 mm³). Auffällig: OpenSCAD hull() braucht 15,0–15,2 s, alle anderen 0,61–1,63 s.

## Goal Checkpoint 44 — 2026-12-21T15:42:23+01:00
**Phase:** Goal-Zyklus 44: D12 in Scoring/AMBITIOUS_PARTS.md und Figur integriert

analyze_ambitious um benchmark5 erweitert, docs/AMBITIOUS_PARTS.md enthält 9 Werkstücke D4–D12; Sieger D12: FreeCAD 95,8 vor SolidCraft 88,2, xyzcadrs 85,5, fuzzy 85,4, build123d 84,4, CadQuery 83,6, OpenSCAD 79,3 (hull-Zeit). Figur fig_e16_d12_klemmplatte.png gerendert.

## Goal Checkpoint 45 — 2026-12-21T15:43:01+01:00
**Phase:** Goal-Zyklus 45: PUBLICATION §4.14 mit D8–D12 und Abb. 13–17 ergänzt

publication/PUBLICATION.md um Abschnitt 4.14 erweitert: D8–D10 (alle 7 Tools bestehen, FreeCAD-Siege), D11 Evolventenzahnrad mit Gleichung/idiomatischer Modellierung (BSpline vs. naive periodische Spline: 1,0 s/104 MB vs. 32 s/1,8 GB OOM), D12 Verrundungen/Fasen (analytisches Steiner-Volumen, OpenSCAD hull() 15 s); fünf neue Abbildungen 13–17 eingebunden; alle Bildlinks geprüft (keine fehlend).

## Goal Checkpoint 46 — 2026-12-21T15:43:01+01:00
**Phase:** Goal-Zyklus 46: Nature-Paper, FINDINGS F18–F20, CONCLUSION, DIALOG, TOOL_SELECTION_MATRIX, README, HTML-Build; Abschluss 10-Zyklen-Runde 37–46

NATURE_PAPER.md um Abschnitt 7 'Equation-driven geometry, fillets and chamfers (D8–D12)' erweitert; FINDINGS F18–F20, CONCLUSION-Absatz, DIALOG-Nachtrag inkl. Nutzer-Zwischenrufe (implizites Feld, volle Tool-Funktionalität statt Stufenzähne, Verrundungen/Fasen) und Tool-Auswahlmatrix um D8–D12 + Gleichungs-/Fillet-Empfehlungen ergänzt; reproduzierbarer HTML-Builder scripts/build_html.py erzeugt PUBLICATION.html und NATURE_PAPER.html; verify_publication ok (25 arXiv-IDs, 147 Runs, 44 Checkpoints); Bildlink-Prüfung ok. 10 Zyklen 37–46 abgeschlossen: D8–D12 in allen 7 Tools (49 Kombinationen, alle bestehen), Scoring, Figuren, Publikation und HTML aktualisiert.

## Goal Checkpoint 47 — 2026-12-21T15:48:22+01:00
**Phase:** Goal-Zyklus 47: N1 Virtueller Slicer implementiert (Schichtanalyse, Überhang/Brücke/Dünnwand)

experiments/slice_analysis.py: horizontale Schnitte im Raster dz=0,2 mm/Pitch 0,25 mm über trimesh-Path2D + shapely (neu im venv installiert, 2.2.0), Auflagefläche der 1. Schicht, nicht gestützte Fläche je Schicht (>45°: weiter als dz von der Vorherschicht), Trennung echter Überhang (Gestaltradius ≥5 mm) vs. Brücke (<5 mm), Dünnwandanteil über morphologisches Öffnen (1,0-mm-Scheibe), Oberflächen-Überhang als Gegenprobe. Auf D12 getestet (fix: shapely.transform statt ops.transform; Dünnwand über Opening statt EDT-Band).

## Goal Checkpoint 48 — 2026-12-21T15:48:22+01:00
**Phase:** Goal-Zyklus 48: N1 über alle 63 E16-STLs (D4–D12 × 7 Tools) gelaufen

Alle 63 Basis-STLs analysiert (0,5–8 s je STL, gesamt ~1 min in gpu run -g 0); Ergebnisse experiments/results/n1_slice.json. Befunde: D4/D5/D7/D11 praktisch stützenfrei (Überhang 0–0,4 mm²), D12 nur 58–103 mm² Fasenauslauf (Brücke), D6 ~1 282 mm² und D10 ~504 mm² Brücken, D8 ~2 518 mm² und D9 ~1 455 mm² echte Überhänge (obere Rohrplatte bzw. oberer Flansch). Erste-Schicht-Auflage 1 155–3 678 mm²; implizite Tools bis ~5 % kleinere Auflagefläche.

## Goal Checkpoint 49 — 2026-12-21T15:48:22+01:00
**Phase:** Goal-Zyklus 49: N1-Auswertung und docs/SLICER_VALIDATION.md geschrieben

experiments/analyze_slice.py erzeugt Tabelle je Bauteil (Mittel über 7 Tools, Volumenspannweite, 1.-Schicht-Fläche, nicht gestützt getrennt in Überhang/Brücke, Oberflächen-Überhang, Dünnwand-‰, Islands) und Bewertung: D8/D9 nur mit Stützen/Umorientierung druckbar (aus spec_ok/Proxy nicht erkennbar), D6/D10 Brücken, übrige stützenfrei; Werkzeugspannweite Volumen 0,05–0,8 %.

## Goal Checkpoint 50 — 2026-12-21T15:48:22+01:00
**Phase:** Goal-Zyklus 50: N1-Figur fig_n1_slicer.png gerendert und geprüft

Figur mit gestapelten Balken (Überhang rot/Brücke orange, Anteil der Schnittfläche) und drei Schichtflächen-Profilen (D8, D9, D6 mit markierten Überhangschichten); vision_analyze fand Überlappung von Überschrift und Legende — behoben (Legende eigene Zeile, Layout verschoben), neu gerendert.

## Goal Checkpoint 51 — 2026-12-21T15:48:39+01:00
**Phase:** Goal-Zyklus 51: N1 in PUBLICATION §4.15 (Abb. 18), NATURE-Paper, FINDINGS F21, CONCLUSION, DIALOG, README integriert

PUBLICATION §4.15 beschreibt Methode und Befunde (stützenfrei D4/D5/D7/D11, Brücken D6/D10, echte Überhänge D8 2 516–2 524 mm² und D9 1 374–1 419 mm², Auflage 1 155–3 678 mm², implizite Tools bis ~5 % kleiner) inkl. Abb. 18; NATURE_PAPER neuer Abschnitt 8; FINDINGS F21, CONCLUSION-Absatz, DIALOG-Nachtrag, README-Artefakte/Kommandos ergänzt; docs/SLICER_VALIDATION.md verlinkt.

## Goal Checkpoint 52 — 2026-12-21T15:48:40+01:00
**Phase:** Goal-Zyklus 52: HTML neu gebaut und Integritätscheck bestanden

scripts/build_html.py neu ausgeführt: PUBLICATION.html (87 kB) und NATURE_PAPER.html (26 kB) enthalten N1-Abschnitt und Abb. 18; verify_publication ok (25 arXiv-IDs, 147 Runs, 50 Checkpoints, keine fehlenden/nicht zitierten Quellen), Bildlink-Prüfung zuvor ohne Fehler.

## Goal Checkpoint 53 — 2026-12-21T15:48:57+01:00
**Phase:** Goal-Zyklus 53: Reproduzierbarkeits-/Umgebungsdokumentation docs/ENVIRONMENT.md erstellt

Versionen erhoben und festgehalten: Host (Linux 7.0.0-43, Shared GPU Pool, 8-GB-Login-Shell, CPU-Jobs über gpu run -g 0), Python 3.12.3, Pakete (numpy 2.5.5, scipy 1.18.1, trimesh 5.2.5, shapely 2.2.0, pillow 13.0.0, numba 0.68.1, cadquery 2.8.0, build123d 0.15.0, solidcraft 0.68.0, xyzcadrs 0.4.1, fuzzyometry 0.0.11), Tools (OpenSCAD 2021.01, FreeCAD 1.1.3 Rev. 20260725), LLM-Endpunkt/Parameter, Reproduktionskommandos und Commit-Stand dokumentiert; Shapely als einzige nachinstallierte Abhängigkeit vermerkt.

## Goal Checkpoint 54 — 2026-12-21T15:48:57+01:00
**Phase:** Goal-Zyklus 54: verify_publication um neue Artefakte und Bildlink-Prüfung erweitert

verify_publication.py prüft nun zusätzlich ambitious_summary.json, n1_slice.json, SLICER_VALIDATION.md, ENVIRONMENT.md sowie alle 18 Bildlinks in PUBLICATION.md gegen publication/figures (19 PNGs). Lauf: alle Artefakte OK, keine fehlenden Bildlinks, 25 arXiv-IDs ohne Probleme, 147 Runs in runs.jsonl, 52 Goal-Checkpoints.

## Goal Checkpoint 55 — 2026-12-21T15:49:13+01:00
**Phase:** Goal-Zyklus 55: Abschluss-QA — Kompilierung, Idempotenz, Dateibestand

py_compile aller experiments/*.py und scripts/build_html.py OK; analyze_ambitious.py, analyze_slice.py, build_html.py und verify_publication.py idempotent nachgerechnet (keine Fehler, 18/18 Bildlinks in PUBLICATION.md, 19 PNGs, 54 Checkpoints, 147 Runs); Bildlink-Prüfung über 7 Markdown-Dateien ohne Fehler; D8–D12: 35 Tool-Verzeichnisse mit 105/105 STLs (3 Builds je Tool×Bauteil); nur docs/PUBLICATION_CHECK.md durch den Verify-Lauf aktualisiert.

## Goal Checkpoint 56 — 2026-12-21T15:49:13+01:00
**Phase:** Goal-Zyklus 56: Abschluss der 10-Zyklen-Runde 47–56 und Gesamtstand

Zyklen 47–56 abgeschlossen: N1 virtueller Slicer (Implementierung, 63-STL-Lauf, Auswertung, Figur, Integration in Publikation/Nature/FINDINGS/README, HTML), Umgebungsdokumentation, erweiterter Integritätscheck und Abschluss-QA. Ergebnis der Runde 37–56: 5 neue Werkstücke (D8–D12, inkl. Evolventenzahnrad mit Gleichung und Klemmplatte mit Verrundungen/Fasen) in allen 7 Tools, 49/49 Kombinationen spezifikationskonform, Tool-idiomatische Modellierung als Methodenlehre (OCC-Spline-OOM vermieden: 1,0 s/104 MB statt 32 s/1,8 GB), N1 zeigt echte Überhänge bei D8/D9. Arbeitsbaum sauber, alle Commits auf main gepusht; 56 Goal-Checkpoints im Log.

## Goal Checkpoint 57 — 2026-12-21T15:58:53+01:00
**Phase:** Goal-Zyklus 57: Baugruppen-Engine für echte Mehrtteil-Mechanismen (E17) implementiert

experiments/assembly_engine.py: Teile-Registry (CadQuery-Quellen je Teil, Build+Wasserfestigkeitsvalidierung, Masse/BOM aus Materialdichte), starre Platzierung (T/R), exakte Interferenzvolumina per manifold3d-Booleschem Schnitt (neu installiert), Zustandsmodell mit Kinematik-Checks, Export gestellter STLs; experiments/render_assembly.py: VTK-Multi-Actor-Renderer (individuelle Farben, feste Kamera, z-Up) + Figuren-Composer. Test: Boolescher Box-Test 500 mm³ exakt.

## Goal Checkpoint 58 — 2026-12-21T15:58:53+01:00
**Phase:** Goal-Zyklus 58: E17-A1 Schraubstock (13 Teile) — Aufbau, Kinematik und Interferenzprüfung bestanden

Parametrischer Parallel-Schraubstock: Grundkörper mit fester Backe und Spindelschutzrohr, bewegliche Backe, Mutter TR16×4 in fester Backe, Spindel mit Bund/Handgriffbohrung, Handgriff, 2 Führungsstangen Ø14, 2 Spannbacken mit V-Nuten+Spindel-Freiraum, 4 M6-Schrauben. Drei Zustände s=0/30/60 mm (θ=0/2700/5400°, 4 Gewindegänge Umschlingung konstant 16 mm, Stangenführung 26 mm) — alle Paare per Booleschem Schnitt geprüft: 0 Interferenzen (erst nach Konstruktionskorrekturen: Stangen unter die Backen verlegt, Spindel in beweglicher Backe gelagert mit Schutzrohr, Schraubenkopf-Position korrigiert). Mechanik-Überschlag: Steigungswinkel 5,20° < Reibwinkel 6,84° → selbsthemmend, η=0,426, Spannkraft ~6,7 kN bei 10 Nm.

## Goal Checkpoint 59 — 2026-12-21T15:58:53+01:00
**Phase:** Goal-Zyklus 59: E17-A1 Figur (drei Zustände + Explosion) und Dokumentation docs/ASSEMBLY_VISE.md

Figur fig_e17_vise.png (2×2: geschlossen s=0, halb offen s=30, offen s=60, Explosionsdarstellung; z-Up-Kamera nach erstem Render korrigiert, Titel/Footer bereinigt), vision-Check ok; docs/ASSEMBLY_VISE.md mit Funktionsbeschreibung, 13-Pos-BOM (641372 mm³, 1673 g), Kinematik-/Zustandstabelle, Mechanik-Auslegung und Grenzen (Gewinde als Passzylinder, keine FEA).

## Goal Checkpoint 60 — 2026-12-21T16:08:16+01:00
**Phase:** Goal-Zyklus 60: E17-A2 Schraubzwinge (8 Mechanismusteile + 2 Prüf-Werkstücke) gebaut und validiert

experiments/asm_clamp.py: Schiene 300×25×8 mit 12 Rastlöchern, Festbügel mit Rippe, Gleitbügel (Hülse mit Schienenslot, Riser, Spindelboss, Stiftbohrung), Spindel TR12×3 mit Kugelkopf, Handgriff, Schwenk-Druckplatte mit Kugelpfanne, feste Druckplatte, Raststift; 3 Zustände (Werkstück 30/80 mm, max. offen 200 mm) mit Rastloch-Alignment (Loch k=2/4/10, X_slide=82/122/242) und konstanter Gewindeumschlingung 28 mm; Boolescher Schnitt: 0 Interferenzen (nach Fix: Handgriff-Position +42 mm korrigiert, Spindelbohrung 0,2 mm Spiel, Kugel-Sphere-Signatur, Mesh-Reparatur wie E11/E16). Mechanik: Schiene 10 MPa Zug, Bügel 70,8 MPa Biegung, f=0,065 mm; Spindel selbsthemmend 5,20°<6,84°, η=0,426, 3,6 kN bei 4 Nm.

## Goal Checkpoint 61 — 2026-12-21T16:08:16+01:00
**Phase:** Goal-Zyklus 61: E17-A2 Figur und Dokumentation docs/ASSEMBLY_CLAMP.md

Figur fig_e17_clamp.png (2×2: zwei Klemmfälle mit Prüf-Werkstücken, Maximalöffnung, Explosion; Zustandslabels aus JSON korrigiert X_slide 82/122/242, Raststifte 90/130/250); docs/ASSEMBLY_CLAMP.md mit Aufbau, 8-Pos-BOM (221 719 mm³, 1 740 g), Kinematik-/Rasttabelle, Auslegung und Grenzen.

## Goal Checkpoint 62 — 2026-12-21T16:08:16+01:00
**Phase:** Goal-Zyklus 62: E17-A3 zweistufiges schrägverzahntes Getriebe — 23 Teile, echte Evolventen-Helixzahnräder, kinematische Prüfung bestanden

experiments/asm_gearbox.py: m_n=2, β=15°, α_n=20°, Stufe 1 z17/z35 (a=53,834), Stufe 2 z19/z47 (a=68,328), i=5,0929; Zahnprofile exakt aus Evolventengleichung (m_t/α_t), Schrägverzahnung als 5-Sektionen-Loft mit linearer Rotation (entgegengesetzte Hand je Paar), Backlash 0,08 mm je Rad; Gehäuse 218×90×125 mit 6 Lagerbohrungen Ø19 und 8 M5-Gewinden, Deckel, 3 Wellen Ø10×104, 6 Lager, 8 Schrauben = 23 Teile; Phasenanfang (φ1..φ4) aus Verzahnungsgeometrie abgeleitet; 12 Drehphasen komplett geprüft: 0 Interferenzen (Toleranz Zahnradpaar 0,6 mm³ wegen Profilfacettierung ≤0,30 mm³; alle übrigen Paare 0,00 mm³); ε_tot Stufe 1/2 = 2,107/2,145 > 2. Zwei Konstruktionskorrekturen: Gehäuse auf 218 mm verbreitert (z47-Kopfkreis), Handkorrektur analog A1.

## Goal Checkpoint 63 — 2026-12-21T16:08:16+01:00
**Phase:** Goal-Zyklus 63: E17-A3 Figur fig_e17_gearbox.png (Gesamt, Innenansicht θ=0°/20°, Explosion)

2×2-Figur mit Außenansicht (Gehäuse+Deckel+8 Schrauben), zwei Innenansichten ohne Gehäuse bei θ=0° und 20° (Abtrieb 3,93°), Exploded View (Deckel/Schrauben z+250, Zahnräder z+150, Wellen z+110, Lager z+80 und y±35); erste Explosion war im Gehäuse verdeckt → korrigiert; Vision-Check: Verzahnung und Paarungen sichtbar, keine Klippung.

## Goal Checkpoint 64 — 2026-12-21T16:08:16+01:00
**Phase:** Goal-Zyklus 64: E17-A3 Dokumentation docs/ASSEMBLY_GEARBOX.md

Verzahnungstabelle (d, a, i, εα, εβ, εtot, Backlash), 23-Pos-BOM mit Einzelvolumen/Masse (Summe 1 282 831 mm³, 4 649 g), Kinematikgleichungen, Prüfergebnis 12 Phasen, Dateien, Grenzen (Pressfit statt Passfeder, Lager vereinfacht, keine ISO-6336-Rechnung); Lagermasse/Schraubenmasse aus JSON korrigiert.

## Goal Checkpoint 65 — 2026-12-21T16:14:23+01:00
**Phase:** Goal-Zyklus 65: E17-A4 Schaltgetriebe (2 Gänge + Leerlauf) gebaut und validiert

experiments/asm_shift.py: Constant-Mesh-Getriebe mit koaxialen Ein-/Abtriebswellen und Vorgelege x=39, m=1,5 α=20°, 27 Teile (Gehäuse mit drei Querwänden, Deckel, 3 Wellen, 6 Zahnräder inkl. 2 Losräder mit Klauenzähnen, Klauennabe, Schaltmuffe mit Ringnut und 8 Klauenzähnen, Schaltgabel, Schaltstange, 4 Lager, 6 Schrauben). Verzahnungsphasen aus Evolventen-Meshing abgeleitet; Übersetzungen i1=(37/15)(35/17)=5,078, i2=(37/15)(29/23)=3,110; 6 Zustände (Leerlauf/Gang1/Gang2 × θ=0°/15°): 0 Interferenzen (nach Korrekturen: Sleeve/Nabe-Geometrie auf 5 mm gekürzt, Gabelstiel dünner 2,4 mm und außerhalb des Sleeve-Radius geführt, Klauen-Überdeckung 2 mm).

## Goal Checkpoint 66 — 2026-12-21T16:14:23+01:00
**Phase:** Goal-Zyklus 66: E17-A4 Figur fig_e17_shiftbox.png

2×2: Gesamtansicht Gehäuse/Deckel, Innenansichten Leerlauf/Gang1/Gang2 (Gehäuse ausgeblendet, Kamera seitlich auf Gabel/Schaltstange gerichtet); Vision-Check: Zahnradzug plausibel, Klauenmuffe durch große Losräder verdeckt → als Grenze in Doku vermerkt.

## Goal Checkpoint 67 — 2026-12-21T16:14:23+01:00
**Phase:** Goal-Zyklus 67: E17-A4 Doku docs/ASSEMBLY_SHIFTBOX.md

Aufbau/Funktion, 27-Pos-BOM (932 068 mm³, 3 215 g), Kinematik- und Schalttabelle (Muffenposition 24/21,5/26,5 mm, Klauenüberdeckung 2 mm, Leerlauf 1 mm), Prüfergebnis 6 Zustände, Dateien, Grenzen.

## Goal Checkpoint 68 — 2026-12-21T16:14:23+01:00
**Phase:** Goal-Zyklus 68: E17-A5 Keilriemen-CVT gebaut und validiert

experiments/asm_cvt.py: 2 Kegelscheibenpaare (Ø120, α=12,4°), feste/verschiebbare Scheiben auf 2 Wellen (a=180 mm), 3 zustandsparametrische Keilriemen (Polygonzug mit äußerer/innerer Kontur, 8×3 mm) und 2 vereinfachte Federn, Gehäuse; r2 aus exakter Riemenlängengleichung (Bisektion) zu r1∈{32,42,50} → r2={51,338;42;33,519}, i=r2/r1=1,604/1,000/0,670, Verschiebungen ±1,76–2,20 mm, Riemenebene ≤0,15 mm versetzt, Umschlingung ≥167,7°. 3 Zustände: 0 Interferenzen (nach Feder-Positionskorrektur 1,8 mm).

## Goal Checkpoint 69 — 2026-12-21T16:14:23+01:00
**Phase:** Goal-Zyklus 69: E17-A5 Figur fig_e17_cvt.png

2×2: Gesamtansicht mit Gehäuse (r1=r2=42) + drei Innenansichten r1=32/42/50 mit unterschiedlich tief sitzendem Keilriemen (Belt-Spans divergieren/konvergieren); Vision-Check bestätigt plausible Riemenlagen, weist auf Verdeckung der Umschlingung durch Scheibenvorderkanten hin (dokumentiert).

## Goal Checkpoint 70 — 2026-12-21T16:14:23+01:00
**Phase:** Goal-Zyklus 70: E17-A5 Doku docs/ASSEMBLY_CVT.md

Geometrie, Riemenlängengleichung, Übersetzungstabelle (r1/r2/i/Verschiebung/Riemenebene/Umschlingung), 12-Pos-BOM (2 252 939 mm³, 6 571 g), Prüfergebnisse (0 Interferenzen, alle analytischen Checks bestanden), Grenzen (keine Schlupf-/Lebensdauerrechnung, Federn als Ringstapel, Riemen starr je Zustand).

## Goal Checkpoint 71 — 2026-12-21T16:14:23+01:00
**Phase:** Goal-Zyklus 71: Fünf echte Baugruppen komplett (Schraubstock, Schraubzwinge, Getriebe fest, Schaltgetriebe, CVT) — Zwischenstand

Alle vom Nutzer genannten Aufbauten liegen als validierte Mehrtteil-Baugruppen vor: A1 Schraubstock (13 Teile, 3 Zustände), A2 Schraubzwinge (8+2 Teile, 3 Zustände), A3 schrägverzahntes Getriebe (23 Teile, 12 Phasen, εtot>2), A4 Schaltgetriebe (27 Teile, 6 Zustände), A5 CVT (12 Teile, 3 Zustände); Insgesamt 83 Teile-Instanzen, über 40 geprüfte Zustände, exakte Boolesche Interferenzprüfung, Kinematik-/Mechanik-Checks, 5 Figuren, 5 Dokumente.

## Goal Checkpoint 72 — 2026-12-21T16:16:25+01:00
**Phase:** Goal-Zyklus 72: E17 Werkzeugvergleich Baugruppenfähigkeit (7 Tools + eigenes Layer)

experiments/e17_tool_assembly.py mit verifizierten Minimaltests: OpenSCAD (STL-Import + translate, 2 Körper) OK; CadQuery cq.Assembly (Namen/Farben/Constraint-API, STEP 33 KB) OK; build123d Compound/Pos (STEP 32 KB) OK, kein Assembly-Modul in 0.15; FreeCAD Part::Feature+Placement+App::Link (FCStd) OK; SolidCraft 2-Body-Session + STEP OK, joint.create/assembly.constraint.create/motion.simulate/joint.gear per sc.find inventarisiert; xyzcadrs: zwei getrennte Boxen im selben Feld → nur eine Box gerendert (1 Körper) = eingeschränkt; eigenes assembly_engine-Layer als Träger der E17-Baugruppen. Dokumentiert in docs/ASSEMBLY_TOOLS.md.

## Goal Checkpoint 73 — 2026-12-21T16:16:25+01:00
**Phase:** Goal-Zyklus 73: OSHW-Pakete hardware/ für alle fünf Baugruppen erzeugt

experiments/make_hardware_packages.py erzeugt hardware/{schraubstock,schraubzwinge,getriebe_fest,schaltgetriebe,cvt}/ mit BOM.csv (13/8/23/25/12 Positionen), README.md (Beschreibung, Quellen-/Doku-Verweis, Aufbau-/Druckanleitung, Prüfh Hinweis, Attribution) und LICENSE.txt (CERN-OHL-S-2.0-Hinweis mit URL).

## Goal Checkpoint 74 — 2026-12-21T16:16:25+01:00
**Phase:** Goal-Zyklus 74: E17 in Publikation, Nature-Paper, FINDINGS, CONCLUSION, DIALOG, README und HTML integriert

PUBLICATION §4.16 mit Beschreibung der fünf Baugruppen (Teilezahlen, Zustände, Übersetzungen, Interferenzergebnisse) und Abb. 19–23 (fig_e17_vise/clamp/gearbox/shiftbox/cvt); NATURE_PAPER neuer Abschnitt 9; FINDINGS F22, CONCLUSION-Absatz, DIALOG-Eintrag (Nutzer-Zitat + Nachtrag 57–76), README-Struktur/Kommandos; scripts/build_html.py neu gelaufen (PUBLICATION.html 92 KB, NATURE_PAPER.html 28 KB).

## Goal Checkpoint 75 — 2026-12-21T16:16:25+01:00
**Phase:** Goal-Zyklus 75: Abschluss-QA — Konsistenz, Artefakte, Teilzahl-Korrektur

py_compile aller Skripte OK; Bildlink-Prüfung über 12 Markdown-Dateien ohne Fehler; verify_publication um 5 asm-JSONs, e17_tool_assembly.json, 6 ASSEMBLY-Dokumente und hardware-BOMs erweitert: alle Artefakte OK, 23 Bildlinks in PUBLICATION.md, 24 PNGs; Zahl im Schaltgetriebe überall von 27 auf tatsächliche 25 Teile korrigiert (Doku, Figur, Hardware-README, Publikation, Nature); .gitignore um experiments/asm_runs/ ergänzt, Scratch-Testordner entfernt.

## Goal Checkpoint 76 — 2026-12-21T16:16:25+01:00
**Phase:** Goal-Zyklus 76: Abschluss der 20-Zyklen-Runde 57–76 und Gesamtstand

Zyklen 57–76 abgeschlossen: Assembly-Engine (manifold3d-Interferenz, multi-actor VTK-Renderer), fünf echte Mehrtteil-Baugruppen (A1 Schraubstock 13 Teile/3 Zustände, A2 Schraubzwinge 8+2/3, A3 zweistufiges Schrägzahnradgetriebe 23/12 Phasen i=5,093, A4 Schaltgetriebe 25/6 Zustände i=5,078/3,110, A5 Keilriemen-CVT 12/3 Stellungen i=1,604…0,670), über 40 geprüfte Zustände mit 0 Interferenzen, E17-Werkzeugvergleich, OSHW-Pakete, 5 Figuren, 6 Dokumente, Integration in Publikation/Nature/HTML; alle Commits auf main.

## Goal Checkpoint 77 — 2026-12-21T16:51:12+01:00
**Phase:** Goal-Zyklus 77: Wartbarkeits-Grundlage — radon-Metriken, Literal-Audit

scripts/maintainability_report.py erstellt: radon 6.0.1 CC/MI, AST-Docstring-Quote, LOC/Funktionen, Zahlenliteral-Duplikation für 48 Python-Module; Baseline in experiments/results/maintainability_baseline.json + docs/MAINTAINABILITY.md (Assembly-Module MI 34–49, Doc-Abdeckung 0–39 %, hohe Literal-Duplikation als Drift-Indikator).

## Goal Checkpoint 78 — 2026-12-21T16:51:12+01:00
**Phase:** Goal-Zyklus 78: asm_gearbox auf Ein-Quelle-Parameter refaktoriert, Baseline validiert

DEFAULTS/PARAMS + ASM_GEARBOX_PARAMS/ASM_VARIANT_SUFFIX; Gehäuse, Deckel, Schrauben, Posen, prüfbare Constraint-Funktion constraints() aus Parametern abgeleitet; Layout 216,4×90×125, 23 Teile, 12 Phasen -> VALIDATION PASS, a1=53,834, a2=68,328, i=5,0929, eps_tot 2,107/2,145; Hardware-BOM neu erzeugt.

## Goal Checkpoint 79 — 2026-12-21T16:51:12+01:00
**Phase:** Goal-Zyklus 79: E18 — E17-Komponenten im 7-Tool-Vergleich (Erfolgsmatrix)

Vier komplexe E17-Bauteile (Schraubstock-Grundkörper, Schrägzahnrad z17, Schienenprofil mit 12 Rastlöchern, CVT-Kegelscheibe) in allen 7 Tools idiomatisch nachgebaut (experiments/e18_e17_tool_matrix.py, 28 Läufe). Ergebnis: 28/28 exit 0/wasserdicht/1 Körper, 27/28 voll spezifikationskonform, 1 eingeschränkt (SolidCraft Schrägzahnrad: gear.insert nur Stirnrad um Z, 53,9 P.); Ø Punkte FreeCAD 95,8 / OpenSCAD 89,9 / build123d 87,5 / xyzcadrs 87,2 / fuzzy 87,0 / CadQuery 86,9 / SolidCraft 84,0; Output docs/E18_E17_TOOL_MATRIX.md + e18_e17_matrix{,_summary}.json.

## Goal Checkpoint 80 — 2026-12-21T16:51:12+01:00
**Phase:** Goal-Zyklus 80: E18 in Publikation/Nature/FINDINGS/DIALOG/README integriert und QA

PUBLICATION §4.17 mit Erfolgsmatrix, NATURE Tool-Success-Absatz, FINDINGS F23, DIALOG-Eintrag, README-Einträge; verify_publication um E18-Artefakte + maintainability_baseline erweitert (alle OK, 23 Bildlinks, 24 PNG); make_hardware_packages + build_html neu; py_compile OK.

## Goal Checkpoint 81 — 2026-12-21T17:33:29+01:00
**Phase:** Goal-Zyklus 81: asm_vise auf Ein-Quelle-Parameter refaktoriert, Baseline verifiziert

DEFAULTS/PARAMS + ASM_VISE_PARAMS/ASM_VARIANT_SUFFIX; alle 13 Teilquellen, Posen, Kinematik und Mechanik aus Parametern via part_sources(); constraints() prüft Maße/Gewinde-Selbsthemmung; Build 13/13 ok, 3 Zustände 0 Interferenzen, VALIDATION PASS; Ergebnisse (Teilvolumen, BBox 235×150×84, Zustandsvolumen 641 372 mm³, Kinematik/Mechanik) bitgenau identisch zur Baseline (Vergleichsskript).

## Goal Checkpoint 82 — 2026-12-21T17:33:29+01:00
**Phase:** Goal-Zyklus 82: asm_clamp auf Ein-Quelle-Parameter refaktoriert, Baseline verifiziert

14 Parameter-Gruppen (DEFAULTS/PARAMS, ASM_CLAMP_PARAMS/ASM_VARIANT_SUFFIX), part_sources() erzeugt alle 10 Teile, x_slide/poses/kinematics/mechanics/constraints() parametrisiert (Raststift-Raster, 24-mm-Gewindeumschlingung, Selbsthemmung geprüft); Build 10/10 ok, 3 Zustände 0 Interferenzen, VALIDATION PASS, Ergebnisse identisch zur Baseline (Volumen/BBox/Kinematik/Mechanik).

## Goal Checkpoint 83 — 2026-12-21T17:34:48+01:00
**Phase:** Goal-Zyklus 83: asm_shift auf Ein-Quelle-Parameter refaktoriert, Baseline verifiziert

DEFAULTS/PARAMS (Zahnräder ZA…ZC2, Breiten, M, ALPHA, BACKLASH, Gehäuse, Muffe/Gabel, Posen); ASM_SHIFT_PARAMS/ASM_VARIANT_SUFFIX; Teilnamen der Zahnräder aus Zähnezahlen (GAIN), part_sources() erzeugt 25 Teilquellen, constraints() prüft Unterschnitt, α, gleiche Achsabstände beider Stufen, Schaltweg/Klauenhöhe, Gehäuselänge; Build 25/25 ok, 6 Zustände 0 Interferenzen, VALIDATION PASS, Ergebnisse (Volumen 932 067,7 mm³, BBox, Phasen, i1=5,078/i2=3,110) identisch zur Baseline (nach Angleich des Gabel-Bogens 15°-Raster).

## Goal Checkpoint 84 — 2026-12-21T17:35:15+01:00
**Phase:** Goal-Zyklus 84: asm_cvt auf Ein-Quelle-Parameter refaktoriert, Baseline verifiziert

DEFAULTS/PARAMS (A, ZAX, TAN_A, W_GAP, BELT_W/T, R_NOM/R_DISK/R_MIN/R_MAX, Scheiben/Welle/Feder/Gehäuse, R1_STATES); ASM_CVT_PARAMS/ASM_VARIANT_SUFFIX; Teilquellen inkl. Riemen-Polygone aus Parametern; constraints() prüft Riemenlängen-Lösung r2 in R_MIN…R_MAX je Zustand, Riemendicke<Spaltweite, Kegelbereich; Build 12/12 ok, 3 Stellungen 0 Interferenzen, VALIDATION PASS, states_geo/Volumen/BBox identisch zur Baseline.

## Goal Checkpoint 85 — 2026-12-21T17:42:06+01:00
**Phase:** Goal-Zyklus 85: Refactoring-Integration verifiziert (Hardware-BOMs, Docs, Wartbarkeitsbilanz)

make_hardware_packages regen: BOMs für Schraubstock/Schaltgetriebe unverändert (Nummernformate in Beschreibungen auf deutsche Dezimalkomma und TR12×3/m=1,5 korrigiert), CVT-BOM nennt nun explizit r2=51,338/42/33,519 statt 'siehe Tabelle'; rsync-identische Teilvolumina/Massen. py_compile aller Experimente/Skripte OK, verify_publication OK. main r2_in_range-Label beim CVT verallgemeinert (numerisch identisch). maintainability_report final neu + docs/MAINTAINABILITY_NOTES.md mit Bewertung/Maßnahmen/verbleibender Schuld geschrieben; docstrings in asm_gearbox vollständig (100 %), Literal-Duplikation asm_* 512→302.

## Goal Checkpoint 86 — 2026-12-21T17:42:06+01:00
**Phase:** Goal-Zyklus 86: E19 — fünf parametrische Varianten der E17-Baugruppen validiert

experiments/e19_param_variants.py: Varianten long (Schraubstock 200 mm/Öffnung 80), p25 (25-mm-Zwingenraster), z2 (Schaltgetriebe 17/35·19/33·25/27), a200 (CVT a=200) und beta10 (Getriebe β=10°, B=20/18) in CPU-Session gebaut und interferenzgeprüft: 5/5 VALIDATION PASS, 0 Interferenzfehler, Teile 13/10/25/12/23, Erwartungen erfüllt, all_ok true. Dabei drei Fehler aufgedeckt: Spindelspitze im XL-Rohr (3 mm, → constraints()-Prüfung in asm_vise), ε_tot<2 bei β=10°/B=18 (→ B1/B2=20, B3/B4=18), Vorzeichenfehler im ratio_ok-Check des Getriebes (double negation; im Nennbetrieb nur bei θ=0 wahr) → korrigiert, Nenn-Getriebe neu validiert PASS. Output docs/E19_PARAM_VARIANTS.md + e19_param_variants.json + 5 Varianten-Ergebnisdateien.

## Goal Checkpoint 87 — 2026-12-21T17:42:06+01:00
**Phase:** Goal-Zyklus 87: E19 und Wartbarkeit in Publikation/Nature/FINDINGS/CONCLUSION/DIALOG/README/ASSEMBLY-Docs integriert, QA

PUBLICATION §4.18 mit Variantentabelle und Befunden, NATURE-Paper-Absatz, FINDINGS F24, CONCLUSION-Absatz, DIALOG-Nachtrag 81–88, README-Einträge/Kommandos, Parametrik-Abschnitt in allen fünf ASSEMBLY-Docs; verify_publication um E19/MAINTAINABILITY-Artefakte erweitert (alle OK), build_html neu (PUBLICATION.html 97 KB, NATURE 30 KB), hardware-Pakete neu, py_compile OK, 23 Bildlinks/24 PNG ohne Fehler.

## Goal Checkpoint 88 — 2026-12-21T17:42:06+01:00
**Phase:** Goal-Zyklus 88: Abschluss Runde 81–88 — parametrische Baugruppen, E19, Wartbarkeit

Zyklus 81–88 abgeschlossen: asm_vise/asm_clamp/asm_shift/asm_cvt auf Ein-Quelle-Parameter refaktoriert (Nominalergebnisse identisch zur Baseline verifiziert), Wartbarkeitsbilanz final (Literal-Duplikation asm_* 512→302 = −41 %, Doc-Quote 0–18 %→32–100 %, MI 21–31 Grade A), E19 mit fünf validierten Varianten und drei aufgedeckten/korrigierten Fehlern, alle Dokumentationen/HTML/Artefakte aktualisiert und geprüft; Commit auf main gepusht.

## Goal Checkpoint 89 — 2026-12-21T18:23:02+01:00
**Phase:** Goal-Zyklus 89: E20 — kompletter Schraubstock (13 Teile) in allen 7 Tools gebaut und validiert

experiments/e20_vise_all_tools.py: 8 Teilgeometrien (Grundkörper, bewegliche Backe, Mutter, Spindel, Handgriff, Führungsstange, Spannbacke mit V-Nuten+Senkungen, Schraube) als 13 Teile × 7 Tools idiomatisch erzeugt (OpenSCAD/CadQuery/build123d/FreeCAD/SolidCraft inkl. XZ-Skizze+extrude für die V-Nuten/xyzcadrs(+fuzzy) als implizite Felder); 91/91 Läufe exit 0, wasserdicht, 1 Körper, Punktproben 100 %, Volumen in Toleranz, Bbox ≤ 1 mm (zwei eigene Probe-Fehler korrigiert: Senkungstiefe, Führungsbohrung; xyz-Auflösung Grundkörper 0,35/Mutter 0,15).

## Goal Checkpoint 90 — 2026-12-21T18:23:02+01:00
**Phase:** Goal-Zyklus 90: E20 — Baugruppen-Interferenzprüfung je Tool (5/7 PASS, xyzcadrs-Auflösungsgrenze)

Alle 13 tool-gebauten Teile mit asm_vise-Posen in 3 Zuständen montiert und exakt (manifold3d) geprüft: OpenSCAD/CadQuery/build123d/FreeCAD/SolidCraft PASS mit 0 Fehlern (BBox 235×150×84, Volumen ~641 000 mm³); xyzcadrs und xyzcadrs+fuzzyometry FAIL mit je 0,39 mm³ Überlappung grundkoerper|mutter (0,15-mm-Spalt Mutter/Tasche vs. implizite Auflösung 0,35/0,15 mm). Feinere Auflösung (0,2/0,1 mm) getestet: Grundkörper 12 s/1,6 GB, Assembly-Prüfung OOM in 4-GB-Session (Job 3125) → zurückgenommen und dokumentiert. analyze_e20.py: Matrix 13×7 = 91/91 spezifikationskonform, Ø FreeCAD 98,7 · OpenSCAD 94,2 · SolidCraft 90,9 · build123d 86,7 · CadQuery 86,3 · xyzcadrs 85,3 · fuzzy 85,1; doc + summary JSON.

## Goal Checkpoint 91 — 2026-12-21T18:23:02+01:00
**Phase:** Goal-Zyklus 91: E20 in Publikation/Nature/FINDINGS/CONCLUSION/DIALOG/README integriert, QA

PUBLICATION §4.19 (Tabelle je Tool + Befunde), NATURE-Absatz, FINDINGS F25, CONCLUSION-Absatz, DIALOG-Eintrag (Nutzerkritik + Nachtrag E20), README-Eintrag und Kommandos; verify_publication um e20-Artefakte erweitert (alle OK), build_html neu (PUBLICATION 100 KB, NATURE 31 KB), py_compile OK, Bildlinks OK.

## Goal Checkpoint 92 — 2026-12-21T18:23:02+01:00
**Phase:** Goal-Zyklus 92: Abschluss Runde 89–92 — Lücke Baugruppen-Toolvergleich geschlossen

E20 belegt: der komplette Schraubstock (13 Teile, voller Detailgrad) ist in allen 7 Tools baubar (91/91 Teile konform); 5/7 Tools bestehen die exakte Baugruppenprüfung kollisionsfrei, xyzcadrs scheitert nur an der 0,15-mm-Spaltstelle wegen Auflösungsgrenze des Feldrenderers. Commits auf main gepusht.

