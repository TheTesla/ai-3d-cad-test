# Ergebnisse (automatisch aus experiments/results/runs.jsonl)

Datenstand: 147 Ergebniszeilen; E1-Primärzellen: 42 (inkl. 5 Token-Budget-Rescues bei DeepSeek).

## E1 Baseline (Single-Shot, T=0.2, Cheatsheet)

Erfolg hierarchisch: build_ok (Exit 0 + STL), spec_ok (wasserfest, 1 Körper, Bbox ±1.5 mm, Volumen ±10 %, alle Probes), functional_ok (spec_ok + druckbar: Overhang ≤30 %, Wanddicke ≥1 mm, Bauraum).

| Tool | n | build_ok | spec_ok | printable | functional_ok | median Tokens | median Build s |
|---|---|---|---|---|---|---|---|
| OpenSCAD | 6 | 6 | 5 | 6 | 5 | 2928 | 0.92 |
| CadQuery | 6 | 6 | 5 | 6 | 5 | 3722 | 2.14 |
| build123d | 6 | 6 | 4 | 6 | 4 | 3956 | 1.83 |
| FreeCAD | 6 | 6 | 5 | 6 | 5 | 3451 | 0.3 |
| SolidCraft | 6 | 4 | 4 | 4 | 4 | 3712 | 0.41 |
| xyzcadrs | 6 | 6 | 4 | 6 | 4 | 4150 | 1.02 |
| xyzcadrs+fuzzy | 6 | 6 | 3 | 6 | 3 | 3987 | 1.73 |

| Modell | n | build_ok | spec_ok | functional_ok | median Tokens | median Modell-Latenz s | median Build s |
|---|---|---|---|---|---|---|---|
| glm | 21 | 19 | 10 | 10 | 2498 | 3.6 | 1.63 |
| deepseek | 21 | 21 | 20 | 20 | 5698 | 22.2 | 1.22 |

Zellmatrix (S = spec_ok, F = functional_ok; Fehlerklasse):

| Aufgabe | Tool | GLM | DeepSeek |
|---|---|---|---|
| T1 Rohrhalter | OpenSCAD | -- (spec_probes) | SF (ok) |
| T1 Rohrhalter | CadQuery | -- (spec_probes) | SF (ok) |
| T1 Rohrhalter | build123d | SF (ok) | SF (ok) |
| T1 Rohrhalter | FreeCAD | -- (spec_bbox) | SF (ok) |
| T1 Rohrhalter | SolidCraft | SF (ok) | SF (ok) |
| T1 Rohrhalter | xyzcadrs | -- (spec_probes) | -- (spec_probes) |
| T1 Rohrhalter | xyzcadrs+fuzzy | -- (spec_probes) | SF (ok) |
| T2 Gehäuse | OpenSCAD | SF (ok) | SF (ok) |
| T2 Gehäuse | CadQuery | SF (ok) | SF (ok) |
| T2 Gehäuse | build123d | -- (spec_probes) | SF (ok) |
| T2 Gehäuse | FreeCAD | SF (ok) | SF (ok) |
| T2 Gehäuse | SolidCraft | -- (api) | SF (ok) |
| T2 Gehäuse | xyzcadrs | SF (ok) | SF (ok) |
| T2 Gehäuse | xyzcadrs+fuzzy | -- (spec_probes) | SF (ok) |
| T3 OSHW-Öffner | OpenSCAD | SF (ok) | SF (ok) |
| T3 OSHW-Öffner | CadQuery | SF (ok) | SF (ok) |
| T3 OSHW-Öffner | build123d | -- (spec_probes) | SF (ok) |
| T3 OSHW-Öffner | FreeCAD | SF (ok) | SF (ok) |
| T3 OSHW-Öffner | SolidCraft | -- (syntax) | SF (ok) |
| T3 OSHW-Öffner | xyzcadrs | SF (ok) | SF (ok) |
| T3 OSHW-Öffner | xyzcadrs+fuzzy | -- (spec_volume) | SF (ok) |

Fehlerklassen E1: ok=30, spec_probes=8, spec_bbox=1, api=1, syntax=1, spec_volume=1

Token-Budget-Artefakt: 7 DeepSeek-Zellen erreichten im Erstlauf das 8192-Token-Limit vollständig im Reasoning (leerer/abgeschnittener Content). Sie wurden mit 32768 Tokens wiederholt (Run-IDs `*_b32k`); Primäranalyse nutzt die Wiederholung, die Truncation-Rate wird als Befund berichtet.

## E2 Deterministischer Reparatur-Loop (max. 3 Runden)

n=42 Zellen. Initial: spec_ok 30/42 (71%), functional_ok 30/42 (71%). Nach Loop: spec_ok 35/42 (83%), functional_ok 35/42 (83%). Verbessert functional_ok: 5, verschlechtert: 0, exakter McNemar p=0.0625.

Reparaturrunden-Verteilung (n_attempts inkl. Erstlauf): 1×30, 2×4, 3×1, 4×7

Nicht-funktionale Zellen im Detail:

| Zelle | Fehler initial | spec0 | func0 | Versuche | Fehler final | spec1 | func1 | Tokens ges. |
|---|---|---|---|---|---|---|---|---|
| T1_rohrhalter_cadquery_glm_r1 | spec_probes | False | False | 4 | syntax | False | False | 8789 |
| T1_rohrhalter_freecad_glm_r1 | spec_bbox | False | False | 2 | ok | True | True | 3452 |
| T1_rohrhalter_openscad_glm_r1 | spec_probes | False | False | 2 | ok | True | True | 2139 |
| T1_rohrhalter_xyzcadrs_deepseek_r1 | spec_probes | False | False | 2 | ok | True | True | 3986 |
| T1_rohrhalter_xyzcadrs_fuzzyometry_glm_r1_v2 | spec_probes | False | False | 4 | syntax | False | False | 10783 |
| T1_rohrhalter_xyzcadrs_glm_r1 | spec_probes | False | False | 4 | syntax | False | False | 10473 |
| T2_gehaeuse_build123d_glm_r1 | spec_probes | False | False | 4 | syntax | False | False | 12948 |
| T2_gehaeuse_solidcraft_glm_r1 | api | False | False | 4 | spec_probes | False | False | 14470 |
| T2_gehaeuse_xyzcadrs_fuzzyometry_glm_r1_v2 | spec_probes | False | False | 4 | syntax | False | False | 17357 |
| T3_osch_flaschenoeffner_build123d_glm_r1 | spec_probes | False | False | 3 | ok | True | True | 9591 |
| T3_osch_flaschenoeffner_solidcraft_glm_r1 | syntax | False | False | 2 | ok | True | True | 4673 |
| T3_osch_flaschenoeffner_xyzcadrs_fuzzyometry_glm_r1_v2 | spec_volume | False | False | 4 | syntax | False | False | 21685 |

## E3 Cheatsheet-Ablation (ohne Dokumentation, T1)

| Tool | Modell | build ohne Doku | spec ohne | func ohne | spec mit | func mit | Fehlerklasse ohne |
|---|---|---|---|---|---|---|---|
| solidcraft | deepseek | False | False | False | True | True | parse |
| solidcraft | glm | False | False | False | True | True | api |
| xyzcadrs | deepseek | False | False | False | False | False | api |
| xyzcadrs_fuzzyometry | deepseek | False | False | False | True | True | runtime |
| xyzcadrs_fuzzyometry | glm | False | False | False | False | False | runtime |
| xyzcadrs | glm | False | False | False | False | False | api |

## E4 Rollen-Pipeline vs. Single-Agent

| Aufgabe | Tool | Modell | spec | func | Versuche | Tokens | E1 spec | E1 func | Review0 | OSH-Score |
|---|---|---|---|---|---|---|---|---|---|---|
| T1_rohrhalter | CadQuery | deepseek | True | True | 1 | 13883 | True | True | pass | None |
| T1_rohrhalter | CadQuery | glm | False | False | 2 | 14682 | False | False | unknown | None |
| T1_rohrhalter | OpenSCAD | deepseek | True | True | 2 | 32092 | True | True | fail | None |
| T1_rohrhalter | OpenSCAD | glm | True | True | 1 | 6125 | False | False | pass | None |
| T2_gehaeuse | CadQuery | deepseek | True | True | 1 | 23057 | True | True | pass | None |
| T2_gehaeuse | CadQuery | glm | True | True | 1 | 7712 | True | True | pass | None |
| T2_gehaeuse | OpenSCAD | deepseek | True | True | 1 | 14100 | True | True | pass | None |
| T2_gehaeuse | OpenSCAD | glm | False | False | 2 | 18990 | True | True | fail | None |
| T3_osch_flaschenoeffner | CadQuery | deepseek | True | True | 1 | 20294 | True | True | pass | 8 |
| T3_osch_flaschenoeffner | CadQuery | glm | True | True | 1 | 10344 | True | True | pass | 8 |
| T3_osch_flaschenoeffner | OpenSCAD | deepseek | True | True | 1 | 11208 | True | True | pass | 8 |
| T3_osch_flaschenoeffner | OpenSCAD | glm | True | True | 2 | 17273 | True | True | unknown | 8 |

## E5 Reviewer-Audit (injizierte Defekte)

| Modell | Bedingung | n | TP (Defekt erkannt) | FN | TN (sauber pass) | FP |
|---|---|---|---|---|---|---|
| glm | code_only | 8 | 6 | 0 | 1 | 1 |
| glm | metrics | 8 | 6 | 0 | 2 | 0 |
| deepseek | code_only | 8 | 6 | 0 | 1 | 1 |
| deepseek | metrics | 8 | 6 | 0 | 2 | 0 |

## E6 Selbstbewertungs-Kalibrierung

| Evaluator | Bedingung | n | functional_ok korrekt | False Positives auf Fehlschlägen | mittl. Konfidenz |
|---|---|---|---|---|---|
| glm | code_only | 6 | 5/6 | 1/3 | 75 |
| glm | metrics | 6 | 4/6 | 2/3 | 89 |
| deepseek | code_only | 6 | 4/6 | 1/3 | 80.7 |
| deepseek | metrics | 6 | 6/6 | 0/3 | 93 |

## E7 Tool-Mikrobenchmark (Referenzgeometrie 20×10×5 mit Loch d=3)

| Tool | LOC | Median s | Min s | Max s | watertight (3/3) | Dreiecke | Volumenfehler % | determinist. Volumen | L=30 Variante ok | Peak RSS MB |
|---|---|---|---|---|---|---|---|---|---|---|
| openscad | 6 | 0.204 | 0.204 | 0.204 | True | 272 | 0.006 | True | True | 6.0 |
| cadquery | 5 | 1.627 | 1.627 | 1.831 | True | 520 | 0.002 | True | True | 456.0 |
| build123d | 7 | 1.628 | 1.424 | 1.628 | True | 520 | 0.002 | True | True | 304.0 |
| freecad | 5 | 0.203 | 0.203 | 0.204 | True | 932 | 0.0 | True | True | 4.0 |
| solidcraft | 7 | 0.203 | 0.203 | 0.204 | True | 4562 | 0.007 | True | True | 6.0 |
| xyzcadrs | 12 | 0.814 | 0.813 | 0.814 | True | 5672 | 1.408 | True | True | 156.0 |
| xyzcadrs_fuzzyometry | 15 | 1.424 | 1.423 | 1.426 | True | 5652 | 1.364 | True | True | 171.0 |
| xyzcad | 10 | 18.096 | 16.266 | 40.463 | True | 5672 | 1.408 | True | True | 724.0 |

## E8 Reproduzierbarkeit / Temperatur (T1, je 3 Repeats)

| Temp | Tool | Modell | n | spec_ok | functional_ok | probe_acc je Repeat | Erfolgsquote |
|---|---|---|---|---|---|---|---|
| 0.2 | OpenSCAD | glm | 3 | 3 | 3 | [1.0, 1.0, 1.0] | 1.0 |
| 0.2 | OpenSCAD | deepseek | 3 | 3 | 3 | [1.0, 1.0, 1.0] | 1.0 |
| 0.2 | CadQuery | glm | 3 | 0 | 0 | [0.95, 0.64, 0.95] | 0.0 |
| 0.2 | CadQuery | deepseek | 3 | 3 | 3 | [1.0, 1.0, 1.0] | 1.0 |
| 0.8 | OpenSCAD | glm | 3 | 3 | 3 | [1.0, 1.0, 1.0] | 1.0 |
| 0.8 | OpenSCAD | deepseek | 3 | 3 | 3 | [1.0, 1.0, 1.0] | 1.0 |
| 0.8 | CadQuery | glm | 3 | 0 | 0 | [0.95, 0.95, 0.95] | 0.0 |
| 0.8 | CadQuery | deepseek | 3 | 3 | 3 | [1.0, 1.0, 1.0] | 1.0 |

## E9 Offener Brief (explorativ)

| Tool | Modell | build | watertight | Komp. | printable | Bbox mm | Overhang | Wanddicke p5 | OSH | Judge avg [func, print, spec, osh, orig] |
|---|---|---|---|---|---|---|---|---|---|---|
| openscad | glm | True | True | 2 | False | [90.0, 40.0, 32.0] | 0.036 | 0.96 | 8 | [2.5, 3, 3, 4, 2.5] |
| cadquery | glm | False | False | None | False | [] | 0 | 0 | 8 | [2.5, 2.25, 3, 3.75, 2.5] |
| cadquery | deepseek | True | True | 1 | True | [150.0, 80.0, 80.0] | 0 | 2.98 | 8 | [4, 4.5, 4.5, 4, 3.25] |
| openscad | deepseek | True | True | 1 | True | [150.0, 90.0, 85.0] | 0 | 2.98 | 8 | [4, 4.5, 4.5, 4, 3.5] |

## OSHW-Doku-Score T3 (deterministisch, 0–8) in E1

| Modell | Tool | OSH-Score | spec_ok | Fehlerklasse |
|---|---|---|---|---|
| glm | OpenSCAD | 8 | True | ok |
| glm | CadQuery | 8 | True | ok |
| glm | build123d | 8 | False | spec_probes |
| glm | FreeCAD | 8 | True | ok |
| glm | SolidCraft | 8 | False | syntax |
| glm | xyzcadrs | 8 | True | ok |
| glm | xyzcadrs+fuzzy | 8 | False | spec_volume |
| deepseek | OpenSCAD | 8 | True | ok |
| deepseek | CadQuery | 8 | True | ok |
| deepseek | build123d | 8 | True | ok |
| deepseek | FreeCAD | 8 | True | ok |
| deepseek | SolidCraft | 8 | True | ok |
| deepseek | xyzcadrs | 8 | True | ok |
| deepseek | xyzcadrs+fuzzy | 8 | True | ok |

## Gesamt-Übersicht

E1 gesamt: spec_ok 30/42 (71%), functional_ok 30/42 (71%).

E2 final: spec_ok 35/42 (83%), functional_ok 35/42 (83%).

