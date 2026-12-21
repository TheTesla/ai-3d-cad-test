# KI-gestützte 3D-Konstruktion für 3D-Druck und Open Source Hardware
### Eine experimentelle Vergleichsstudie mit zwei Sprachmodellen, sieben CAD-Tools und deterministischer Verifikation

**Autor:** AI-CAD Research Lab (Versuchsleiter: Hermes-Agent; Probanden: GLM-5.3-Flash, DeepSeek-V4.1-Flash)
**Datum:** 21. Dezember 2026
**Lizenz des Berichts:** CC BY 4.0 (empfohlen); Code-Artefakte der Probanden sindExperimentdaten.

**Provenienz-Legende.** Jede Aussage ist einer Quelle zugeordnet:
`[EIGENE ERKENNTNIS]` = Messung, Beobachtung oder Entscheidung aus diesem Projekt (Belege in
`experiments/results/`, `docs/RESULTS.md`, `docs/FINDINGS.md`);
`[RECHERCHE]` = Aussage aus geprüfter externer Literatur/Quelle (Schlüssel in
`docs/BIBLIOGRAPHY.md`, verifiziert per arXiv-API, OpenAlex und HTTP);
`[ANNAHME]` = nicht direkt getestete Arbeitsannahme.

---

## Abstract

**[EIGENE ERKENNTNIS]** Wir untersuchen, wie zwei lokale Sprachmodelle (GLM-5.3-Flash,
DeepSeek-V4.1-Flash) mit sieben headless CAD-Tool-Varianten (OpenSCAD, CadQuery, build123d,
FreeCAD, SolidCraft, xyzcadrs, xyzcadrs+fuzzyometry) drei Konstruktionsaufgaben aus Mechanik,
Elektronikgehäuse und Open Source Hardware lösen. Alle Ergebnisse werden deterministisch geprüft:
Build-Exitcode, Wasserfestigkeit, Einzelkörper, Bounding-Box, Volumen, 22–33 Solid/Void-Probes,
Overhang-Anteil, Wanddicke und ein 8-Punkte-OSHW-Dokumentationsscore. In der Baseline (42 Zellen,
Single-Shot, verifizierte Cheatsheets, T=0,2) erreicht DeepSeek **20/21** spezifikationskonforme
und druckbare Bauteile, GLM **10/21** (Sensitivitätsanalyse: unter strenger Erstlauf-Auswertung,
die 8192-Token-Truncations und den Cheatsheet-v1-Fehler als Fehlschlag zählt, 14/21 vs. 10/21;
mit korrigiertem Cheatsheet ohne Token-Rescue 17/21 vs. 10/21). OpenSCAD, CadQuery und FreeCAD
führen bei 5/6, build123d,
SolidCraft und xyzcadrs bei 4/6, xyzcadrs+fuzzyometry bei 3/6. Ein deterministischer
Reparatur-Loop (max. 3 Runden) hebt 30/42 auf 35/42 (McNemar p=0,0625), hilft aber nicht bei allen
Fehlern und kann bei GLM Build-Regressionen auslösen. Ohne Cheatsheet fallen drei unbekanntere
Tools auf 0/6 (API-/Runtime-/Parse-Fehler); ein eigener, per Probes entdeckter Semantikfehler im
fuzzyometry-Cheatsheet zeigt, dass Dokumentationsfehler wie Modellfehler wirken. Eine
Rollen-Pipeline (Spec Engineer → CAD Engineer → Reviewer → OSH Auditor) verbessert die
Erfolgsquote nicht (10/12 wie Single-Shot), kostet aber 4–6× mehr Tokens. 5/21
DeepSeek-Erstläufe wurden durch ein zu kleines Reasoning-Token-Budget abgeschnitten; mit 32768
Tokens bestanden alle 5. Der Tool-Mikrobenchmark zeigt 0,2–1,6 s Build-Zeit (Legacy-xyzcad 18 s),
wasserdichte und deterministische Meshes; implizite Verfahren haben ~1,4 % Volumenfehler bei
0,5 mm Auflösung. Ein eigener OOM-Watchdog (Prozessgruppe, RSS-Cap, `oom_score_adj`) verhindert
Speicherkollaterale; maximaler beobachteter RSS war 468 MB. Unsere Empfehlung ist ein
verifikationsgetriebener Prozess: präzise Spezifikation mit Probes, semantisch getestete
Cheatsheets, ausreichendes Token-Budget, 1–3 deterministische Reparaturrunden, unabhängiger
Validator und explizite OSHW-Checkliste – nicht die Hoffnung auf Rollen-Prompts allein. In einem zusätzlichen Referenzbenchmark mit drei komplexeren Werkstücken (Lagerbock, Gehäuse mit Kühlrippen, organischer Griff) über **alle sieben** Tools gewinnt FreeCAD die Disziplinen Mechanik und Elektronik, xyzcadrs die Organik (glätteste Oberfläche: xyzcadrs+fuzzyometry). Auf dem komplexen D1-Lagerbock besteht GLM in E12 7/7 Zellen, DeepSeek 6/7 (einziger Fehler: OpenSCAD-Doppelkörper deckt Bohrungen zu) – Modellunterschiede sind aufgabenabhängig.

---

## 1. Einleitung

**[EIGENE ERKENNTNIS]** Generative KI verspricht, Konstruktion für 3D-Druck und Open Source
Hardware zu demokratisieren: Ein Prompt soll zu parametrischem CAD-Code werden, der ohne GUI
ausführbar ist und ein druckbares STL liefert. In der Praxis ist die Kette fragil: Modellwahl,
Tool-API, Koordinatensystem, Booleans, Mesh-Qualität, Druckbarkeit und OSHW-Dokumentation sind
unterschiedliche Fehlerquellen. Diese Arbeit untersucht nicht „ob KI CAD kann“, sondern **unter
welchen Bedingungen** ein KI-gestützter Konstruktionsprozess reproduzierbar brauchbare, druckbare
und offene Hardware-Designs erzeugt.

**[RECHERCHE]** Die Forschung zu LLM und CAD hat sich schnell von tokenisierten CAD-Sequenzen zu
ausführbarem CAD-Code entwickelt: Text-to-CadQuery erzeugt CadQuery-Python [xie2025texttocadquery],
CAD-Recode rekonstruiert CAD-Code aus Punktwolken [rukhovich2024cadrecode], CAD-Coder stellt ein
offenes Vision-Language-Modell bereit [doris2025cadcoder], und Text2CAD/Text2CAD-Bench
systematisieren text-zu-parametrisches CAD [khan2024text2cad; wang2026text2cadbench]. Die Survey
von Zhang et al. beschreibt das Feld als schnell wachsend, aber noch ohne umfassende Übersicht
[zhang2025llmcadsurvey].

**[RECHERCHE]** Mehrere Arbeiten betonen, dass **Verifikation und Feedback** kritisch sind:
CADCodeVerify führt iterative Verifikation für CAD-Code ein [alrashedy2024cadcodeverify];
CAD-Assistant nutzt einen VLLM als Planer mit FreeCAD-Python-Werkzeugen und passt Aktionen an die
Geometrie an [mallis2024cadassistant]; IterCAD formuliert CAD-Generierung als Programmreparatur
[wu2026itercad]; ReliCAD fordert die Nutzung deterministischer CAD-Kernel-Fähigkeiten gegen die
Probabilistik der Generierung [zheng2026relicad]. Self-Refine und Self-Debugging zeigen analoge
Effekte für allgemeinen Code [madaan2023selfrefine; chen2023selfdebug].

**[RECHERCHE]** Für Open Source Hardware (OSHW) ist Geometrie allein nicht genug: Die
OSHW-Definition verlangt frei studierbare, änderbare, herstellbare und verbreitbare Designs samt
Dokumentation und Quellen [oshwa_definition]; Standardisierungsarbeiten adressieren Lizenzierung,
Dokumentationsformate und Auffindbarkeit [bonvoisin2020standardisation]; die CERN Open Hardware
Licence v2 ist eine etablierte Lizenzfamilie [cern_ohl_v2]. Für Druckbarkeit existieren
Charakterisierungen, die geometrische und fertigungsbezogene Kriterien verbinden
[fudos2020printability]. Programmierbares CAD hat trotz Abstraktionsstärke eigene
Nutzbarkeitshürden, wie Interviews mit OpenSCAD-Nutzern zeigen [gonzalez2024openscad;
gonzalez2024parametric; gonzalez2024bidirectional].

**[EIGENE ERKENNTNIS]** Aus dieser Gemengelage ergeben sich für uns drei Leitfragen:
(F1) Wie stark unterscheiden sich die zwei Modelle und die sieben Tools bei identischen,
maßhaltigen Aufgaben? (F2) Welche Prozesselemente – Cheatsheets, deterministisches Feedback,
Rollen, OSHW-Checklisten – verbessern messbar das Ergebnis, und zu welchem Preis? (F3) Wie
zuverlässig sind Modell-Selbstbewertungen und Review-Rollen, und welche Infrastruktur (z. B.
OOM-Schutz, Token-Budget) macht solche Experimente reproduzierbar?

**[EIGENE ERKENNTNIS]** Beiträge dieser Arbeit: (a) ein offener, deterministischer Benchmark aus
3 Aufgaben mit 72 Probes und analytischen Referenzwerten; (b) eine matched-pairs-Matrix aus 2
Modellen × 7 Tool-Varianten × 3 Aufgaben (42 Zellen) plus 5 Token-Budget-Rescues und 3
Cheatsheet-v2-Reruns; (c) kontrollierte Tests von Reparatur-Loop, Cheatsheet-Ablation,
Rollen-Pipeline, Reviewer-Audit, Selbstbewertungs-Kalibrierung, Tool-Mikrobenchmark,
Reproduzierbarkeit und offenem Brief; (d) ein dokumentierter OOM-Prozess mit getestetem Guard;
(e) ein vollständig API-verifiziertes Literaturverzeichnis und strikte Trennung eigener versus
recherchierter Aussagen.

---

## 2. Strategie und kritische Prüfung der Vorgehensweise

### 2.1 Ausgangsvorschlag und Kritik
**[EIGENE ERKENNTNIS]** Der Ausgangsvorschlag (zwei Modelle, Rollen, Markdown-Dateien, Tool-
Vergleich, Literatur, Reflexion, `AGENTS.md` nur einmal schreiben) ist tragfähig, hat aber zehn
methodische Schwachstellen, die in `docs/CRITIQUE.md` dokumentiert sind: (K1) Einmal-Prompt statt
Konstruktionsprozess; (K2) Modell-Selbstauskunft als „Erfolg“; (K3) unfaire Tool-Vergleiche ohne
API-Referenz; (K4) Konfundierung Aufgabe × Tool × Modell; (K5) OSHW ist mehr als ein STL;
(K6) Rollen ohne Artefaktgrenzen sind Theater; (K7) metrikarme Bewertung; (K8)
Literatur-Halluzination; (K9) Einzellauf-Fragilität; (K10) Vermischung von Recherche und
eigenen Befunden.

**[EIGENE ERKENNTNIS]** Darauf antworteten zwölf Gegenvorschläge (C1–C12), die jeweils als
prüfbare Änderung getestet wurden (Tabelle 1). Alle in dieser Arbeit berichteten Ergebnisse sind
die Resultate dieser Tests; verworfene Vorschläge bleiben als negative Ergebnisse sichtbar.

| Nr. | Gegenvorschlag | Test | Ergebnis (eigene Daten) |
|---|---|---|---|
| C1 | Ausführung im Loop statt One-Shot | E2 | 30/42→35/42, p=0,0625; 7 Zellen erfolglos |
| C2 | Deterministischer Validator (Probes/Metriken) | alle E | deckt 11/12 E1-Fehler auf, die kein Build-Fehler sind |
| C3 | Cheatsheets + Ablation | E1/E3 | ohne Doku 0/6; mit Doku deutlich besser; eigener Doku-Fehler per Probes gefunden |
| C4 | Faire Matrix statt Prosa | E1 | 42 Zellen, identische Specs/Budgets/Parser |
| C5 | OSHW-Paket-Score | T3/E1 | 14/14 Läufe 8/8 bei expliziter Checkliste |
| C6 | Rollen-Pipeline mit Artefakten | E4 | kein Qualitätsgewinn (10/12), 4–6× Tokens |
| C7 | Selbstbewertungs-Kalibrierung | E6 | Überschätzung ohne Evidenz; Metriken verbessern Kalibrierung |
| C8 | Tool-Mikrobenchmark unabhängig vom Modell | E7 | 0,2–18 s Build, alle wasserdicht, implizit ~1,4 % Volumenfehler |
| C9 | Repeats/Temperatur | E8 | Binärerfolg stabil in Teilmenge, Probe-Genauigkeit variiert |
| C10 | Provenienz- und Konventionsregeln | Doku | `[EIGENE ERKENNTNIS]`/`[RECHERCHE]`/`[ANNAHME]`, Run-IDs, Sentinel-Format |
| C11 | Goal-Reflexion | `scripts/goal` | 12+ Checkpoints; Entscheidungen dokumentiert |
| C12 | Offener Brief | E9 | siehe Ergebnisse; Kreativität vs. Compliance |

*Tabelle 1: Gegenvorschläge und Testergebnisse. [EIGENE ERKENNTNIS]*

### 2.2 Arbeitszyklus und Dokumentationsstruktur
**[EIGENE ERKENNTNIS]** Der Versuchsleiter folgte einem 7-Schritt-Zyklus: Kritik → Gegenvorschlag
→ Test → Entscheidung → Datensammlung → Goal-Reflexion → Publikation (`docs/STRATEGY.md`). Der
Projektzustand liegt in KI-typischen Markdown-Dateien: `README.md`, eingefrorene `AGENTS.md`
(nur Verweise, kein weiterer Schreibzugriff), `docs/STRATEGY.md`, `docs/CRITIQUE.md`,
`docs/EXPERIMENT_PLAN.md`, `docs/ROLES.md`, `docs/METRICS.md`, `docs/HYPOTHESES.md`,
`docs/TOOLS.md`, `docs/OOM_PROCESS.md`, `docs/LITERATURE_REVIEW.md`, `docs/BIBLIOGRAPHY.md`,
`docs/RESULTS.md`, `docs/FINDINGS.md`, `docs/CRITIC_REVIEW.md` und `logs/GOAL_LOG.md`.
**[EIGENE ERKENNTNIS]** Hermes’ `/goal` ist nur in der interaktiven TUI verfügbar; deshalb wurde
die Funktion durch `scripts/goal "Phase" "Reflexion"` ersetzt, das nummerierte, zeitgestempelte
Checkpoints schreibt. Die Reflexionen enthielten echte Strategieänderungen (z. B. Token-Budget-
Erhöhung, Cheatsheet-Korrektur, OOM-Guard, Reduktion des E6-Stichprobenumfangs).

### 2.3 Rollen
**[EIGENE ERKENNTNIS]** Neun Rollen sind in `docs/ROLES.md` und `agents/roles/*.md` definiert:
Versuchsleiter (R0, kein LLM), Spec Engineer (R1), CAD Engineer/Proband (R2), deterministischer
Build-Verifier (R3, Code), Printability Reviewer (R4), OSH Auditor (R5), Adversarial Critic (R6),
Literature Verifier (R7, API-Skript), blinder Judge (R8), Repair Engineer (R9). R1/R2/R4/R5/R8/R9
wurden in E4/E5/E6/E9 tatsächlich mit getrennten Ein-/Ausgaben aufgerufen; R3 ist der Validator;
R6 begutachtete Protokoll und Ergebnisse (`docs/CRITIC_REVIEW.md`); R7 erzeugte das verifizierte
Literaturverzeichnis.

---

## 3. Methoden

### 3.1 Modelle und API
**[EIGENE ERKENNTNIS]** Beide Modelle wurden über die lokale OpenAI-kompatible Schnittstelle
`http://127.0.0.1:4000/v1` angesprochen: `glm-5.3-flash` und `deepseek-v4.1-flash-1214`.
Default: Temperatur 0,2, `max_tokens` nach dem in F4 beschriebenen Artefakt 32768, Timeout 300 s,
bis zu 3 Transport-Retries. Der API-Endpunkt war auch aus der Slurm-Session erreichbar. Alle
Prompts, Antworten, Dateien, Logs und Metriken sind pro Run in `experiments/runs/<run_id>/`
gespeichert; aggregierte Datensätze in `experiments/results/runs.jsonl`.
**[ANNAHME]** Die beiden Modelle sind Stellvertreter für „kleines schnelles Modell“ (GLM) und
„Reasoning-Modell“ (DeepSeek); eine Verallgemeinerung auf andere Modellfamilien ist nicht belegt.

### 3.2 Aufgaben (T1–T3)
**[EIGENE ERKENNTNIS]** Die drei Aufgaben stammen aus unterschiedlichen Bereichen und sind so
gewählt, dass Maße, Positionen und Durchgänge deterministisch per Probes prüfbar sind
(`experiments/tasks.json`):
- **T1_rohrhalter (Mechanik):** Grundplatte 40×30×4 mm, Klemmring Außenradius 15/Innenradius 10,
  Länge 16 entlang Y, Achse bei z=18 (1 mm Überlappung mit der Platte), zwei M4-Durchgangslöcher
  d=4,5 bei x=±15; 22 Probes, Soll-Bbox 40×30×33, Soll-Volumen 10 840 mm³.
- **T2_gehaeuse (Elektronik):** Außen 66×46×26 mm, Wand/Boden 2,5 mm, nach oben offen, vier
  Schraubdome (d=8, Höhe 18 ab Boden, Sackloch d=3,2×10 mm), vier Lüftungsschlitze 2×10 mm in der
  Vorderwand, Kabelausschnitt 12×6 mm in der Rückwand; 33 Probes, Soll-Volumen 24 005 mm³.
- **T3_osch_flaschenoeffner (OSHW):** Platte 70×32×6 mm mit Eckenradius 5, Öffnungsausschnitt
  16×16 mm offen zur +X-Seite, Schlüsselringloch d=6; zusätzlich vollständiges OSHW-Paket
  (`README.md`, `LICENSE` mit SPDX CERN-OHL-S-2.0, `BOM.csv`); 17 Probes, Soll-Volumen 11 606 mm³.
**[EIGENE ERKENNTNIS]** Jede Aufgabe spezifiziert Koordinaten, Einheiten, Einzelkörper,
Wasserfestigkeit und Bauraum. Die Soll-Volumina wurden aus eigenen Referenzimplementierungen
bestätigt (Abweichung der Referenzen < 0,3 %). Die Probes liegen mindestens 0,5 mm von
Soll-Grenzen entfernt, um Meshing-Toleranzen nicht als Fehler zu werten.

### 3.3 Tools und Cheatsheets
**[EIGENE ERKENNTNIS]** Im Vollmatrix (E1/E2) liefen sieben Tool-Varianten: OpenSCAD 2021.01,
CadQuery 2.8.0, build123d 0.15.0, FreeCAD 1.1.3 (`freecadcmd`), SolidCraft 0.68.0 (headless
Python-Client), xyzcadrs 0.4.1 und xyzcadrs+fuzzyometry 0.0.11. xyzcad 0.7.3 (Legacy) lief nur im
Mikrobenchmark (E7). Jedes Tool erhielt ein **verifiziertes Cheatsheet** (`tools/cheatsheets/`)
mit funktionierendem Minimalbeispiel, Aufrufkonvention, API-Eigenheiten und Speicherhinweisen.
**[EIGENE ERKENNTNIS]** Die Cheatsheets wurden nicht nur syntaktisch getestet (Smoke), sondern
durch Referenzimplementierungen mit denselben Probes validiert. Trotzdem enthielt das
fuzzyometry-Cheatsheet zunächst einen Semantikfehler (`max` statt `min` für Union), der per
Probes entdeckt und in v2 korrigiert wurde (F6).

### 3.4 Deterministische Metriken
**[EIGENE ERKENNTNIS]** Jeder Lauf wird in `experiments/validate.py` geprüft:
`build_ok` (Exit 0 + STL), `load_ok`, `watertight` (trimesh `is_watertight` +
`is_winding_consistent`), `components` (Soll 1), `bbox` (Toleranz ±1,5 mm je Achse),
`volume` (Toleranz ±10 %), `probes` (Punkt-in-Mesh, `mesh.contains`), `overhang_frac`
(Flächenanteil abwärtsgerichteter Flächen < −45°, Boden ausgenommen, Grenze 30 %),
`min_thickness_mm` (Ray-Cast-p5 der lokalen Wanddicke, Grenze 1,0 mm), `fits_volume`
(≤220×220×250 mm). Daraus: `spec_ok` (wasserfest, 1 Körper, Bbox, Volumen, alle Probes),
`printable` (spec + Overhang + Wanddicke + Bauraum) und `functional_ok = spec_ok ∧ printable`.
**[ANNAHME]** Diese Metriken sind eine pragmatische Näherung an Druckbarkeit; sie ersetzen weder
Slicer- noch physischen Drucktest. Ein physischer Test wurde aus Ressourcengründen nicht
durchgeführt.

### 3.5 OSHW-Score und Rollen
**[EIGENE ERKENNTNIS]** Der deterministische OSHW-Score (0–8) prüft Dateiexistenz und Inhalte:
Lizenz mit SPDX/OSHW-Kennung, README-Zweck, Druckparameter (Material, Schichthöhe, Düse,
Füllung), BOM mit Header `part,qty`, CAD-Quelle, Build-Anleitung, Attribution, OSHW-Freiheiten.
In E1/E4 zusätzlich LLM-OSH-Auditor (R5) und Printability Reviewer (R4) mit JSON-Ausgabe.
**[EIGENE ERKENNTNIS]** Rollen-Pipeline E4: Spec Engineer erzeugt Checkliste; CAD Engineer baut
mit Checkliste + Cheatsheet; Build/Validator prüft; Reviewer sieht Spec, Code und Rohmetriken
(ohne fertige `spec_ok`-Booleans) und liefert `pass|fail|unknown`; bei `fail` oder
deterministischem Fehlschlag eine Reparaturrunde; bei T3 OSH-Auditor. E5 injizierte 8 Defekte
in Referenzmodelle (falsche Bbox, fehlende Bohrungen, dünner Ring, Zusatzkörper, dünne Wand,
fehlende Dome) plus 2 saubere Referenzen und verglich Reviewer mit/ohne Metriken. E6 ließ beide
Modelle 6 anonymisierte E1-Artefakte (3 Erfolge, 3 Fehlschläge) mit/ohne Rohmetriken bewerten.

### 3.6 Tool-Mikrobenchmark
**[EIGENE ERKENNTNIS]** E7 implementierte ich selbst (nicht die Modelle): Quader L×10×5 mit
Durchgangsloch d=3 bei (L/2,5), je 3 Läufe mit L=20 und 1 Lauf mit L=30, in allen 7 Tools plus
Legacy-xyzcad. Gemessen: Build-Zeit, Wasserfestigkeit, Dreiecke, Volumenfehler gegen
`L·10·5 − π·1,5²·5`, Determinismus (Volumen/Dreiecke über 3 Läufe), Parameteränderung, LOC.

### 3.7 OOM-Prozess
**[EIGENE ERKENNTNIS]** Der Login-Shell zeigte kein endliches cgroup-`memory.max` („max“); die
Slurm-Session 3001 hatte `SLURM_MEM_PER_NODE=17425` MB und 5 Kerne; `free` meldete Host-RAM
(850 GB), was für Budgets unbrauchbar ist. Deshalb wurde `experiments/oom_guard.py` entwickelt
und in jeden Tool-Lauf integriert: eigener Prozessgruppen-Start (`start_new_session`), RSS-Summe
über alle Prozesse der Gruppe, Per-Job-Cap 3200 MB, `oom_score_adj=800`, Timeout-Kill der Gruppe,
Temp-Datei-Logs statt Pipes, Thread-Caps (`OMP/OPENBLAS/MKL=1`, `NUMBA=2`, `MALLOC_ARENA_MAX=2`),
Preflight-Speicherprüfung, Batch-Parallelität 2–3 Worker. Der Fail-Test (Hog alloziert 50-MB-
Blöcke, Cap 150 MB) tötete den Prozess bei 209 MB Peak (Exit −9, `oom_guard_killed=true`).

---

## 4. Ergebnisse

*(Alle Tabellen in diesem Abschnitt sind `[EIGENE ERKENNTNIS]`; vollständige Tabellen in
`docs/RESULTS.md`, Rohdaten in `experiments/results/`.)*

### 4.1 E1 Baseline: Modell dominiert Tool

| Tool | n | build_ok | spec_ok | printable | functional_ok | Median Tokens | Median Build s |
|---|---|---|---|---|---|---|---|
| OpenSCAD | 6 | 6 | 5 | 6 | 5 | 2 928 | 0,92 |
| CadQuery | 6 | 6 | 5 | 6 | 5 | 3 722 | 2,14 |
| build123d | 6 | 6 | 4 | 6 | 4 | 3 956 | 1,83 |
| FreeCAD | 6 | 6 | 5 | 6 | 5 | 3 451 | 0,30 |
| SolidCraft | 6 | 4 | 4 | 4 | 4 | 3 712 | 0,41 |
| xyzcadrs | 6 | 6 | 4 | 6 | 4 | 4 150 | 1,02 |
| xyzcadrs+fuzzy | 6 | 5 | 3 | 3 | 3 | 4 435 | 1,62 |

| Modell | n | build_ok | spec_ok | functional_ok | Median Tokens | Median Latenz s | Median Build s |
|---|---|---|---|---|---|---|---|
| GLM | 21 | 19 | 10 | 10 | 2 498 | 3,6 | 1,63 |
| DeepSeek | 21 | 21 | 20 | 20 | 5 698 | 22,2 | 1,22 |

**[EIGENE ERKENNTNIS]** Der Modellunterschied ist deutlich größer als der Tool-Effekt: DeepSeek
besteht 20/21 Zellen, GLM 10/21. OpenSCAD, CadQuery und FreeCAD sind bei 5/6, build123d,
SolidCraft und xyzcadrs bei 4/6, xyzcadrs+fuzzyometry bei 3/6 (alle drei DeepSeek; GLM 0/3 nach
v2). Fehlerklassen: ok 30, spec_probes 8, spec_bbox 1, spec_volume 1, api 1, syntax 1. **40/42
Läufe bauen ein STL**, aber nur 30/42 sind spezifikationskonform; die Fehler sind überwiegend
semantisch-geometrisch, nicht syntaktisch.

**[EIGENE ERKENNTNIS] Sensitivitätsanalyse der Baseline-Auswertung.** Weil 5 DeepSeek-Zellen ein
Token-Budget-Rescue (`_b32k`) und 6 Fuzzyometry-Zellen ein Cheatsheet-v2-Rerun erhielten, berichten
wir drei Auswertungsregeln:

| Auswertung | GLM spec_ok | DeepSeek spec_ok | Kommentar |
|---|---|---|---|
| Strenger Erstlauf (v1, 8192 Tokens; Truncation = Fehlschlag) | 10/21 | 14/21 | 5 DeepSeek-Parse-Fehler + 2 Geometriefehler |
| Korrigiertes Cheatsheet (v2), ohne Token-Rescue | 10/21 | 17/21 | +3 DeepSeek-Fuzzy-Zellen |
| v2 + Token-Rescue (Primäranalyse) | 10/21 | 20/21 | +3 weitere DeepSeek-Zellen |

**[EIGENE ERKENNTNIS]** Die Richtung (DeepSeek > GLM) ist unter allen drei Regeln stabil, aber
die Effektgröße hängt von der Auswertungsregel ab (4 bis 10 Zellen Differenz). GLM erhielt den
v2-Rerun ebenfalls und blieb bei 0/3 Fuzzyometry; die Lücke ist also nicht nur ein
Dokumentationsartefakt, aber die Primärzahl 20/21 darf nicht ohne diese Tabelle gelesen werden.

**[EIGENE ERKENNTNIS]** Aufgabenbezogen: GLM 2/7 (T1), 4/7 (T2), 4/7 (T3); DeepSeek 6/7 (T1),
7/7 (T2), 7/7 (T3). T1 (Mechanik mit Ring und zwei Bohrungen) ist für GLM am schwersten; die
Fehleranalysen in F3 zeigen typische Ursachen: Rotationsvorzeichen in FreeCAD, nicht wirksames
`translate` in build123d, Top-Face-Boolean in CadQuery, unendliche Zylinderbohrung in impliziten
Feldern, API-Halluzination in SolidCraft, Sketch-Zentrierung in build123d.

### 4.1.1 Visuelle Gegenüberstellung der E1-Ergebnisse
**[EIGENE ERKENNTNIS]** Die folgenden Vergleichsbilder werden automatisch von
`experiments/render_figures.py` aus den tatsächlich gebauten STL-Dateien gerendert (gleiche Kamera
je Aufgabe, zentriert auf die Referenz-Bounding-Box; Statusrahmen und Kennzahlen kommen direkt aus
`runs.jsonl`). Sie machen die numerischen Fehlerklassen visuell nachvollziehbar; Details in
`docs/VISUAL_ANALYSIS.md`.

![E1 T1 Rohrhalter: 2×7-Matrix aus GLM/DeepSeek und sieben Tools](figures/fig_e1_T1_rohrhalter.png)

*Abbildung 1: E1 T1 Rohrhalter. `functional_ok` GLM 2/7, DeepSeek 6/7. GLM/FreeCAD ist sichtbar
verschoben (Bbox-Fehler 9,0 mm, 17/22 Probes); die übrigen orangen Zellen scheitern an 1–2 von 22
Probes bei Bbox-Fehler 0,0 mm und Volumenfehler ≤ 1,6 % und sind im Bild kaum von grünen Zellen
zu unterscheiden. [EIGENE ERKENNTNIS]*

![E1 T2 Gehäuse: 2×7-Matrix aus GLM/DeepSeek und sieben Tools](figures/fig_e1_T2_gehaeuse.png)

*Abbildung 2: E1 T2 Gehäuse. `functional_ok` GLM 4/7, DeepSeek 7/7. GLM/build123d liefert ein
geschlossenes statt oben offenes Gehäuse (24/33 Probes, Overhang 15,2 %); GLM/xyzcadrs+fuzzy
platziert Schlitze/Ausschnitte falsch (29/33); GLM/SolidCraft liefert kein STL (`api`).
[EIGENE ERKENNTNIS]*

![E1 T3 OSHW-Flaschenöffner: 2×7-Matrix aus GLM/DeepSeek und sieben Tools](figures/fig_e1_T3_osch_flaschenoeffner.png)

*Abbildung 3: E1 T3 OSHW-Öffner. `functional_ok` GLM 4/7, DeepSeek 7/7. GLM/xyzcadrs+fuzzy hat
15,3 % Volumenfehler und 1,07 mm Bbox-Fehler; GLM/SolidCraft kein STL (`syntax`). Alle 14 Pakete
erreichen den Doku-Score 8/8 – auch die geometrisch gescheiterten Zellen (Deckeneffekt).
[EIGENE ERKENNTNIS]*

### 4.2 Token-Budget-Artefakt
**[EIGENE ERKENNTNIS]** Im Erstlauf mit `max_tokens=8192` verbrauchten 5/21 DeepSeek-Zellen
sämtliche 8192 Completion-Tokens im Reasoning (`reasoning_tokens=8192`), sodass der Content leer
oder abgeschnitten war. Mit `max_tokens=32768` wiederholt, bestanden alle fünf Zellen `spec_ok`
und `functional_ok`. Die Truncation-Rate von 5/21 (24 %) ist selbst ein Befund: Bei
Reasoning-Modellen misst ein zu kleines Token-Budget primär Budget-Artefakte, nicht
Geometriefähigkeit. Alle Folgeexperimente nutzten 32768 Tokens.

### 4.3 E2 Deterministischer Reparatur-Loop
**[EIGENE ERKENNTNIS]** 42 Zellen, bis zu 3 Reparaturrunden mit Compiler-/Metrikfeedback:
initial 30/42 (71 %), final **35/42 (83 %)**; 5 Zellen verbessert, 0 in `functional_ok`
verschlechtert, exakter McNemar **p=0,0625** – auf α=0,05 also **kein signifikanter Nachweis**,
sondern ein Richtungshinweis. GLM 10→14/21, DeepSeek 20→21/21. Verteilung: 30 Zellen ohne
Reparatur, 4 mit einer, 1 mit zwei, 7 mit drei (erfolglos). Bei 5 GLM-Zellen erzeugte die
Reparatur einen `syntax`-Fehler, obwohl der vorherige Code baute (Build-Regression, die die
Binärmetrik `functional_ok` nicht sichtbar macht, weil die Zellen vorher schon `false` waren);
7 Zellen blieben trotz drei Runden nicht spezifikationskonform, einzelne mit >20k Tokens. Der Loop
ist also ein kostengünstiger Richtungsgewinn mit dokumentierten Regressionen und nichtsignifikantem
Gesamteffekt bei dieser Stichprobengröße.

![E2 Reparatur-Loop: Vorher/Nachher von 5 verbesserten Zellen](figures/fig_e2_repair.png)

*Abbildung 4: E2 vorher/nachher der 5 verbesserten Zellen (GLM 4, DeepSeek 1; 30 initial
funktional, 7 erfolglos nach 3 Runden). Sichtbare Korrekturen: verschobener Ring (FreeCAD T1),
fehlende/verschobene Bohrung (OpenSCAD T1), überflüssige Ringgeometrie (xyzcadrs T1), falsch
geschnittener Öffner (build123d T3), Syntaxfehler ohne STL (SolidCraft T3). Nicht gezeigt sind die
5 GLM-Build-Regressionen `baubar→syntax`; bis zu 21,7k Tokens pro erfolgloser Zelle.
[EIGENE ERKENNTNIS]*

### 4.4 E3 Cheatsheet-Ablation
**[EIGENE ERKENNTNIS]** Ohne Cheatsheet (T1, SolidCraft/xyzcadrs/fuzzyometry × 2 Modelle):
**0/6** `build_ok`/`spec_ok`; Fehlerklassen api (3), runtime (2), parse (1). Mit Cheatsheet
bestanden in E1 dieselben Tools teils (SolidCraft GLM+DeepSeek, Fuzzyometry DeepSeek v2,
xyzcadrs teils). Zusätzlich zeigt der eigene Cheatsheet-Fehler (F6): Dokumentation wirkt kausal –
eine falsche Boolesche Regel im Snippet erzeugte bei DeepSeek 0/3, nach Korrektur 3/3.
**[EIGENE ERKENNTNIS]** Einschränkung: Der Vergleich ist kein randomisierter A/B-Test innerhalb
derselben Zellen (die „mit“-Werte stammen aus E1/E1v2), n=6, und das Wilson-95 %-KI für 0/6 reicht
von 0 % bis 46 %; die Ablation ist ein starker Hinweis, kein präziser Effektschätzer. Ein
kontrollierter A/B-Test mit Repeats ist als Folgeexperiment vorgesehen.

### 4.5 E4 Rollen-Pipeline
**[EIGENE ERKENNTNIS]** 12 Zellen (OpenSCAD/CadQuery × 3 Aufgaben × 2 Modelle): GLM 4/6,
DeepSeek 6/6 → **10/12**. Im selben Zellset erreicht E1 (Single-Shot) 10/12, E2 (deterministischer
Reparatur-Loop, max. 3 Runden) **11/12** – bei Median 2 928 (E1), 3 835 (E2) und **14 391**
(E4) Tokens. Es gibt zwei Richtungswechsel gegenüber E1: GLM OpenSCAD T1 `fail→pass` und GLM
OpenSCAD T2 `pass→fail` (netto 0). Reviewer-Verdikte waren teils `unknown` oder falsch; der
OSH-Auditor vergab für alle T3-Läufe 8/8 (Deckeneffekt, konsistent mit dem deterministischen
Doku-Score 8/8 in E1). Die Pipeline strukturiert den Prozess, liefert in dieser Stichprobe aber
gegenüber dem deutlich billigeren deterministischen Reparatur-Loop keinen Qualitätsgewinn; der
Vergleich E4 vs. E1 misst zudem Pipeline+Reparatur gegen Single-Shot (der faire Vergleichsarm
mit Reparatur ist E2).

### 4.6 E5 Reviewer-Audit (injizierte Defekte)
**[EIGENE ERKENNTNIS]** 8 Defektvarianten (T1: falsche Bbox, fehlende Bohrungen, dünner Ring,
Zusatzkörper; T2: dünne Wand, fehlende Dome; deterministisch alle `functional_ok=false`) plus
2 saubere Referenzen (`functional_ok=true`) wurden vom Validator vermessen und von GLM/DeepSeek
als Reviewer einmal nur mit Code, einmal mit Code + Rohmetriken bewertet. Ergebnis:

| Modell | Bedingung | n | TP (Defekt erkannt) | FN | TN (sauber pass) | FP |
|---|---|---|---|---|---|---|
| GLM | code_only | 8 | 6 | 0 | 1 | 1 |
| GLM | metrics | 8 | 6 | 0 | 2 | 0 |
| DeepSeek | code_only | 8 | 6 | 0 | 1 | 1 |
| DeepSeek | metrics | 8 | 6 | 0 | 2 | 0 |

**[EIGENE ERKENNTNIS]** Alle sechs Defekte waren im Code erkennbar und wurden von beiden Modellen
erkannt (Sensitivität 6/6). Ohne Metriken klassifizierte jedes Modell eine **saubere** Referenz
falsch als `fail` (GLM: T2; DeepSeek: T1; Spezifität 1/2); mit Rohmetriken klassifizierten beide
alle 8 Fälle korrekt (Spezifität 2/2). Die Metriken sind also der entscheidende Evidenzkanal
gegen Übervorsicht/Fehlklassifikation; ein LLM-Review ohne Messdaten ersetzt den Validator nicht.
Die Stichprobe enthält allerdings nur code-sichtbare Defekte; für subtile Meshing-Fehler wäre die
Sensitivität vermutlich niedriger. Wegen n=8 (davon nur 2 saubere Referenzen) sind die
Spezifitätszahlen explorativ; die Wilson-KI für 2/2 reicht von ~16 % bis 100 %. Die Aussage
„Metriken beseitigen die beobachteten False Positives“ ist daher ein Hinweis, kein belegter
Populationseffekt.

### 4.7 E6 Selbstbewertungs-Kalibrierung
**[EIGENE ERKENNTNIS]** Beide Modelle bewerteten 6 anonymisierte E1-Artefakte (3 Erfolge, 3
Fehlschläge) mit und ohne Rohmetriken; Ground Truth war der Validator:

| Evaluator | Bedingung | n | functional_ok korrekt | FP auf Fehlschlägen | FN auf Erfolgen | mittl. Konfidenz |
|---|---|---|---|---|---|---|
| GLM | code_only | 6 | 5/6 | 1/3 | 0/3 | 75,0 |
| GLM | metrics | 6 | 4/6 | 2/3 | 0/3 | 89,0 |
| DeepSeek | code_only | 6 | 4/6 | 1/3 | 1/3 | 80,7 |
| DeepSeek | metrics | 6 | 6/6 | 0/3 | 0/3 | 93,0 |

**[EIGENE ERKENNTNIS]** Die Evidenz hilft modellabhängig: DeepSeek verbessert sich von 4/6 auf
6/6, als es Rohmetriken erhält (es erkennt dann z. B., dass die globalen Bohrungen des
xyzcadrs-Artefakts die Ringwand schneiden). GLM verschlechtert sich dagegen von 5/6 auf 4/6,
obwohl seine Konfidenz von 75 auf 89 steigt: In einem Fall ignoriert es die fehlgeschlagenen
Probes und bewertet ein Fuzzyometry-Artefakt mit Vertrauen 82 als funktional. Ohne Evidenz
überschätzt GLM ein fehlgeschlagenes xyzcadrs-Artefakt mit Konfidenz 72/88 als funktional.
Das bestätigt H6 nur qualifiziert: Metriken verbessern Kalibrierung bei einem starken
Reasoning-Modell, aber nicht automatisch bei jedem Modell; steigende Konfidenz ist kein Beweis
für gestiegene Korrektheit.

### 4.8 E7 Tool-Mikrobenchmark

| Tool | LOC | Median s | Wasserfest (3/3) | Dreiecke | Volumenfehler % | L=30 ok | Peak RSS MB |
|---|---|---|---|---|---|---|---|
| OpenSCAD | 6 | 0,20 | ja | ~140 | 0,010 | ja | 6 |
| CadQuery | 5 | 1,63 | ja | ~176 | <0,001 | ja | 456 |
| build123d | 7 | 1,63 | ja | ~176 | <0,001 | ja | 304 |
| FreeCAD | 5 | 0,20 | ja | ~180 | <0,001 | ja | 4 |
| SolidCraft | 7 | 0,20 | ja | ~180 | 0,007 | ja | 6 |
| xyzcadrs | 12 | 0,81 | ja | ~1 500 | 1,41 | ja | 156 |
| xyzcadrs+fuzzy | 15 | 1,42 | ja | ~1 500 | 1,36 | ja | 171 |
| xyzcad (Legacy) | 9 | 18,10 | ja | ~1 500 | 1,41 | ja | 724 (erster Lauf; danach ~393) |

**[EIGENE ERKENNTNIS]** Alle Tools liefern wasserdichte, deterministische Meshes und
funktionierende Parameteränderung; B-Rep-Tools sind volumetrisch exakt, implizite Tools haben
auflösungsbedingt ~1,4 % Volumenfehler. Build-Zeit ist mit 0,2–1,6 s (Legacy 18 s) vernachlässigbar
gegenüber Modelllatenz (3,6–22 s). Der Unterschied zwischen Tools liegt eher in API-Eigenheiten
und Modellvertrautheit als in Rohperformance. **Einschränkungen:** Die LOC-Spalte zählt keine
Boilerplate/Imports und ist nicht als Komplexitätsmaß vergleichbar; die Referenzgeometrie
(Quader mit Loch) ist trivial und testet keine Fillet-/Boolean-Ketten, Sketches oder Baugruppen.
xyzcad (Legacy) zeigt mit 724 MB Peak im ersten Lauf ein OOM-Risiko bei komplexerer Geometrie –
ein weiterer Grund, xyzcadrs zu bevorzugen. Ein zweiter Mikrobenchmark mit der T2-Referenz
ist als Folgeexperiment vorgesehen.

### 4.9 E8 Reproduzierbarkeit/Temperatur
**[EIGENE ERKENNTNIS]** 3 Repeats × 2 Temperaturen × 2 Tools × 2 Modelle (T1): Die
Binärerfolge sind in dieser Teilmenge stabil (GLM OpenSCAD 3/3 bei 0,2 und 0,8; GLM CadQuery 0/3
bei beiden; DeepSeek 3/3 überall), aber die Probe-Genauigkeit variiert (GLM CadQuery 0,64–0,95 bei
T=0,2; 0,95 bei T=0,8). Temperatur 0,8 zeigte keinen systematischen Vorteil. Ein Einzellauf kann
bei knapp verfehlten Probes kippen; für belastbare Rankings sind Repeats nötig.

### 4.10 E9 Offener Brief (explorativ)
**[EIGENE ERKENNTNIS]** Ohne feste Maße, aber mit OSHW-Paketpflicht, wurden 4 offene Entwürfe
(2 Modelle × OpenSCAD/CadQuery) erzeugt und von beiden Modellen blind per Rubrik je zweimal
bewertet (16 Gutachten). Ergebnis: 2/4 Entwürfe sind druckbar und funktional (beide von
DeepSeek; OpenSCAD 150×90×85 mm, CadQuery 150×80×80 mm, Wanddicke p5 2,98 mm, Overhang 0 %,
Wasserfest, 1 Körper). GLM scheitert: OpenSCAD-Entwurf hat 2 getrennte Körper, Bbox 90×40×32 mm
und Wanddicke p5 0,96 mm (`printable=false`); CadQuery-Entwurf baut nicht (`build_ok=false`).
**Trotzdem erreichen alle vier Pakete den deterministischen OSHW-Score 8/8** – Dokumentation ist
mit expliziter Dateiliste also auch im offenen Brief erreichbar, während die Geometrie stärker
variiert. **[EIGENE ERKENNTNIS]** Zwei methodische Befunde: (a) Der DeepSeek-OpenSCAD-Lauf
verbrauchte bei `max_tokens=32768` erneut 32 768 Tokens komplett im Reasoning (leerer Content,
`parse`-Fehler); mit `max_tokens=65536` bestand er (50 684 Completion-Tokens, davon 47 716
Reasoning) – das Token-Budget muss bei offenen Aufgaben noch größer sein als bei engen Specs.
(b) Die LLM-Gutachter waren nicht unabhängig vom Stil/Modell: GLM-Gutachter bewerteten die
GLM-Entwürfe mit Funktion 4/5, DeepSeek-Gutachter dieselben Entwürfe mit 1–2,5/5; bei den
DeepSeek-Entwürfen urteilten beide hoch (4–5). Blinde LLM-Judges sind daher nur eingeschränkt
ein belastbares Qualitätsmaß und ersetzen deterministische Metriken nicht.

![E9 Offener Brief: 2×2-Matrix der Freiform-Entwürfe mit Metriken und Judge-Score](figures/fig_e9_open_brief.png)

*Abbildung 5: E9 Offener Brief (n=4). Nur 2/4 Entwürfe sind druckbar (beide DeepSeek);
GLM/OpenSCAD hat 2 Körper und Wanddicke p5 0,96 mm, GLM/CadQuery baut kein STL. Trotzdem 4×
Doku-Score 8/8. Judge-Mittel: GLM-Entwürfe 3,00/2,80 vs. DeepSeek 4,10/4,05 – mit objektiver
Qualität konfundiert, kein isolierter Bias-Nachweis. [EIGENE ERKENNTNIS]*

### 4.11 E11 Komplexe Werkstücke: Tool-Stärken je Disziplin
**[EIGENE ERKENNTNIS]** Um über das triviale Box-mit-Loch aus E7 und die einfachen LLM-Aufgaben
aus E1 hinauszugehen, habe ich drei komplexere Referenzwerkstücke in **allen sieben** Tools
(OpenSCAD, CadQuery, build123d, FreeCAD, SolidCraft, xyzcadrs, xyzcadrs+fuzzyometry) parametrisch
implementiert und je zweimal plus einmal als parametrische Variante gebaut: **D1 Lagerbock**
(Mechanik: Grundplatte, Lagerblock mit Querbohrung Ø20, Rippen, Montagebohrungen), **D2 Gehäuse**
(Elektronik: Wände/Boden, 4 Bossen mit Sackbohrung, 4 Lüftungsschlitze, Kabelausschnitt,
4 Kühlrippen) und **D3 Griff** (Organik: Basisscheibe, Stiel und Bogen aus 18 Kugeln/SDF-Blends).
Bewertung: Exit 0 + STL, wasserdicht, 1 Körper, Bbox ±1,5 mm, Volumen ±5 % (±6 % Organik),
14 Probes, Determinismus, Varianten-Build; 100-Punkte-Rubrik (Genauigkeit 40, Build-Zeit 15,
RAM 10, Parametrik 15, LOC 10, Mesh-Robustheit 10). Details in `docs/COMPLEX_BENCHMARK.md`.

| Tool | D1 Mechanik | D2 Gehäuse | D3 Organik | Ø Punkte | Ränge (D1/D2/D3) |
|---|---|---|---|---|---|
| FreeCAD | **98,6** | **97,2** | 87,0 | **94,3** | 1 / 1 / 3 |
| SolidCraft | 81,3 | 86,5 | 84,7 | 84,2 | 3 / 3 / 4 |
| OpenSCAD | 85,0 | 86,7 | 77,7 | 83,1 | 2 / 2 / 7 |
| xyzcadrs | 74,7 | 81,7 | **88,9** | 81,8 | 6 / 5 / 1 |
| build123d | 78,3 | 82,3 | 82,3 | 81,0 | 4 / 4 / 5 |
| CadQuery | 77,9 | 81,1 | 78,9 | 79,3 | 5 / 6 / 6 |
| xyzcadrs+fuzzy | 72,9 | 76,5 | 87,2 | 78,9 | 7 / 7 / 2 |

*Tabelle E11: Punkte je Disziplin (alle sieben Tools in jeder Zeile). [EIGENE ERKENNTNIS]*

![E11: 3 Disziplinen × 7 Tools — STL-Vergleich mit Bewertung](figures/fig_e11_complex.png)

*Abbildung 6: E11 — alle 21 Referenzbauten (3 Werkstücke × 7 Tools) mit gleicher Kamera je Werkstück,
Status und Kennzahlen. [EIGENE ERKENNTNIS]*

![E11: Punkte-Matrix je Disziplin und Tool](figures/fig_e11_scores.png)

*Abbildung 7: E11 — Ergebnis-Matrix; Spalten nach Gesamtmittel sortiert. [EIGENE ERKENNTNIS]*

**[EIGENE ERKENNTNIS] Welches Tool ist für welche Aufgabe am besten?** Alle 21 Kombinationen
bestehen `spec_ok` – die Unterschiede liegen in Zeit, Speicher, Code-Aufwand, Parametrik und
Glätte. **Mechanik/Präzision:** FreeCAD (98,6 P.; 0,30 s, exakt) vor OpenSCAD (85,0) und
SolidCraft (81,3); implizite Tools (xyzcadrs 74,7, fuzzy 72,9) brauchen mehr Code (22–24 LOC vs.
12–15) und Zeit. **Elektronik/Gehäuse:** FreeCAD (97,2 P.; 0,61 s) vor OpenSCAD (86,7) und
SolidCraft (86,5); CadQuery/build123d brauchen mehr RAM (321–464 MB). **Organik/Freiform:**
xyzcadrs (88,9 P.; 0,81 s) vor xyzcadrs+fuzzy (87,2) und FreeCAD (87,0); xyzcadrs+fuzzy liefert
die glätteste Oberfläche (0,7 % Kantenanteil >45° vs. 0,9–1.8 % B-Rep/xyzcadrs) zum Preis von
+3,3 % Volumen durch die SDF-Blends. **OpenSCAD** ist in D1/D2 stark (zweiter Platz), aber in D3
mit 66,8 s (vs. 0,8–3,1 s) und 632 MB das langsamste Tool – CSG vieler Kugeln ist teuer.
**build123d** (4/4/5) und **CadQuery** (5/6/6) sind mittig; **SolidCraft** ist der konsistenteste
Allrounder (3/3/4). **Glätte/Organik-Spezialist** ist xyzcadrs+fuzzyometry. **Messhinweis:**
FreeCAD zeigte in D1 nur 4 MB Peak-RSS (Messartefakt; D2/D3 100–188 MB); der Vorsprung bleibt
auch ohne RAM-Punkte bestehen.

### 4.12 E12: Sprachmodelle auf dem komplexen D1-Lagerbock
**[EIGENE ERKENNTNIS]** Als Brücke zwischen E1 (einfache LLM-Aufgaben) und E11 (von mir
implementierte komplexe Referenzen) lösten beide Modelle die D1-Aufgabe (Grundplatte, Lagerblock,
Querbohrung Ø20, zwei Rippen, zwei Montagebohrungen) in **allen sieben** Tools je einmal
(Single-Shot, T=0,2, max_tokens 32768, Rollen-Prompt `cad_engineer` + verifiziertes Cheatsheet,
kein Repair; Validierung identisch zu E11-D1). Ergebnis: **GLM 7/7**, **DeepSeek 6/7**.
GLM braucht Median 2 170 Tokens/2,4 s, DeepSeek 6 483 Tokens/17,3 s. Der einzige Fehlschlag
(DeepSeek/OpenSCAD) ist ein semantischer CSG-Fehler: Das Modell erzeugt ein Top-Level-`union()`
mit dem vollen Körper und zusätzlich ein `difference()` mit einer Kopie; OpenSCAD vereinigt
beide top-level Objekte, sodass das ungeschnittene `union()` die Bohrungen wieder zufüllt –
Volumen +23,1 %, 10/14 Probes, Bbox korrekt (`spec_volume`). Das ist ein lehrreiches Beispiel
dafür, dass Compiler-/Syntaxprüfung semantische CSG-Strukturfehler nicht findet.

![E12: Sprachmodelle auf komplexem D1-Lagerbock (2×7-Matrix)](figures/fig_e12_llm_d1.png)

*Abbildung 8: E12 — GLM 7/7, DeepSeek 6/7 auf dem komplexen D1-Lagerbock; einziger Fehler:
DeepSeek/OpenSCAD (`spec_volume`, Bohrungen durch doppeltes `union()` zugedeckt).
[EIGENE ERKENNTNIS]*

**[EIGENE ERKENNTNIS]** Gegenüber E1 (GLM 10/21, DeepSeek 20/21 auf einfacheren Aufgaben)
dreht sich das Bild auf der streng koordinatenspezifizierten D1-Aufgabe; mit n=7 je Modell und
nur einem diskordanten Paar ist das keine Signifikanzaussage (exakter McNemar p=1,0), sondern
ein Hinweis, dass Modellunterschiede von Aufgabenklarheit und Fehlermechanismen abhängen.

### 4.13 E16 Anspruchsvolles Bauteil: Getriebe-Zahnrad in allen 7 Tools
**[EIGENE ERKENNTNIS]** Als anspruchsvolleres Antriebsteil wurde ein vereinfachtes Stirnzahnrad
(N=17 Stufenzähne, Modul 2,5, Breite 12, Nabe Ø20×24, Bohrung Ø10 mit Passfeder-Nut, sechs
Leichtbaulöcher) samt Variante N=19 identisch in **allen sieben** Tools implementiert (72
Zahlelemente, Booleans; 10 Probes; analytisches Referenzvolumen). Alle sieben Tools bestehen Basis
und Variante (Volumenfehler 0,17–0,28 %, Bbox 0,13–0,19 mm, wasserdicht, 1 Körper, deterministisch).
Punkte: **OpenSCAD 90,8** (2,64 s, 70 MB), FreeCAD 89,3, xyzcadrs 88,0, xyzcadrs+fuzzy 87,9,
SolidCraft 85,9, build123d 81,2, CadQuery 81,0 (476 MB). Details: `docs/AMBITIOUS_PARTS.md`,
Abbildung `figures/fig_e16_d4_zahnrad.png`. Das englischsprachige Nature-Stil-Manuskript mit
Forschungsfrage, Ergebnissen und Conclusion liegt als `publication/NATURE_PAPER.md` bei.

![E16 D4 Getriebe: Zahnrad (2×7-Matrix, Basis und Variante)](figures/fig_e16_d4_zahnrad.png)

*Abbildung 9: E16 D4 — Stirnzahnrad in allen 7 Tools, Basis (N=17) und Variante (N=19). [EIGENE ERKENNTNIS]*

**[EIGENE ERKENNTNIS]** Weitere anspruchsvolle Bauteile nach demselben Muster (alle 7 Tools,
Basis + Variante, identische Validierung): **D5 Kreiselpumpe-Laufrad** (Rückenscheibe, Nabe,
6 radiale Schaufeln, 6 Ausgleichsbohrungen) — Sieger FreeCAD 96,6, OpenSCAD 89,3, SolidCraft 86,2;
**D6 Faltenfilter** (Innenrohr, 24 Faltenplatten, Endkappen) — Sieger OpenSCAD 92,5, SolidCraft 91,4,
FreeCAD 88,1; **D7 Kettenrad** (12 Zähne, Nabe, Nut, Leichtbaulöcher) — Sieger FreeCAD 93,5,
OpenSCAD 91,8, SolidCraft 89,3; jeweils alle 7 Tools spezifikationskonform (Details
`docs/AMBITIOUS_PARTS.md`).

![E16 D5 Kreiselpumpe-Laufrad (2×7-Matrix)](figures/fig_e16_d5_pumpe.png)

*Abbildung 10: E16 D5 — Kreiselpumpen-Laufrad mit 6 Schaufeln in allen 7 Tools. [EIGENE ERKENNTNIS]*

![E16 D6 Faltenfilter (2×7-Matrix)](figures/fig_e16_d6_filter.png)

*Abbildung 11: E16 D6 — Faltenfilter mit 24 Falten in allen 7 Tools. [EIGENE ERKENNTNIS]*

![E16 D7 Kettenrad (2×7-Matrix)](figures/fig_e16_d7_kettenrad.png)

*Abbildung 12: E16 D7 — Kettenrad (12 Zähne) in allen 7 Tools. [EIGENE ERKENNTNIS]*

### 4.14 Weitere Bauteile D8–D12: Gleichungsmodellierung, Verrundungen und Fasen
**[EIGENE ERKENNTNIS]** Fünf weitere Werkstücke wurden nach demselben Muster in **allen sieben**
Tools implementiert, zweimal gebaut und mit parametrischer Variante validiert:
**D8 Rohrbündel-Wärmetauscher** (2 Rohrplatten Ø60×6, 7 Rohre Ø6, 2 Stutzen; Variante H 60→72) —
Sieger FreeCAD 97,8, OpenSCAD 85,2, SolidCraft 83,8; **D9 Flanschkupplung** (2 Flansche Ø50×8,
Nabe, Bohrung mit Passfeder-Nut, 4 Schraubenlöcher; Variante L 20→28) — Sieger FreeCAD 97,0,
OpenSCAD 87,1, SolidCraft 86,8; **D10 Stehlager/Lagerbock** (Grundplatte 80×26×8, Gehäusezylinder
Ø36×26, Bohrung Ø24, 2 Stützwangen; Variante Achshöhe 30→34) — Sieger FreeCAD 96,1, OpenSCAD 93,3,
SolidCraft 92,5. Alle 21 Kombinationen D8–D10 bestehen (Volumenfehler 0,003–0,17 % gegen
analytische Referenz, Bbox ≤0,02 mm, 100 % Probes).

**[EIGENE ERKENNTNIS] D11 Evolventen-Stirnzahnrad** (M=3, N=15, α=20°, Variante N=17): Anders als
die vereinfachten Stufenzähne in D4 werden die Flanken hier aus der Evolventengleichung
inv(α_r)=tan(α_r)−α_r, φ(r)=π/(2N)+inv(α)−inv(acos(r_b/r)) erzeugt. Jedes Tool reizt dabei seine
eigene Kurvenfähigkeit aus: BSpline-Flanken mit echten Kopf-/Fußbögen in CadQuery (makeSpline),
build123d (make_spline+three_point_arc), FreeCAD (Part.BSplineCurve+ArcOfCircle); natives
`gear.insert` in SolidCraft; Polygonzug in OpenSCAD (kein Spline-Primitiv); analytisches implizites
Feld mit derselben inv()-Formel in xyzcadrs. Alle sieben bestehen (Volumenfehler ≤0,06 %, Bbox
≤0,024 mm, Probes 100 %): FreeCAD 89,3, SolidCraft 88,1, xyzcadrs 85,5, fuzzy 85,2, OpenSCAD
83,8, build123d 78,0, CadQuery 76,6. **[EIGENE ERKENNTNIS] Methodisch:** Eine naive periodische
Spline durch alle 270 Profilpunkte brachte OCC auf 32–45 s und ~1,8 GB RAM (im 4-GB-Job vom
OOM-Guard abgebrochen); die idiomatische Konstruktion aus Flanken-BSplines und Bögen braucht in
FreeCAD 1,0 s/104 MB, in build123d 2,0 s/325 MB. Ein Tool nicht schwächer zu nutzen als es ist,
ist also nicht nur fairer Vergleich, sondern auch der effizientere Modellierungsweg.

**[EIGENE ERKENNTNIS] D12 Verrundete Klemmplatte mit Fasen** (60×40×12, alle 12 Außenkanten R3
verrundet, Zentralbohrung Ø16 und 4 Bohrungen Ø6 mit 1,5-mm-Fasen oben/unten; Variante R=4):
CadQuery, build123d, FreeCAD und SolidCraft nutzen ihre fillet-/chamfer-Operationen, OpenSCAD baut
die Verrundung über hull() aus 8 Kugeln und schneidet Kegel für die Fasen, xyzcadrs nutzt ein
exaktes Rounded-Box-SDF und einen analytischen Fasenradius r(z). Alle sieben bestehen mit
Volumenfehler ≤0,05 % am analytischen Steiner-Referenzvolumen (23882,9 mm³); Sieger FreeCAD 95,8
(0,61 s), SolidCraft 88,2, xyzcadrs 85,5; OpenSCAD letzter (79,3), weil hull() 15,0 s braucht
(alle anderen 0,61–1,63 s). Details: `docs/AMBITIOUS_PARTS.md`, Abb. 13–17.

![E16 D8 Rohrbündel-Wärmetauscher (2×7-Matrix)](figures/fig_e16_d8_waermetauscher.png)

*Abbildung 13: E16 D8 — Rohrbündel-Wärmetauscher in allen 7 Tools, Basis und Variante (H=60→72). [EIGENE ERKENNTNIS]*

![E16 D9 Flanschkupplung (2×7-Matrix)](figures/fig_e16_d9_kupplung.png)

*Abbildung 14: E16 D9 — Flanschkupplung in allen 7 Tools, Basis und Variante (L=20→28). [EIGENE ERKENNTNIS]*

![E16 D10 Stehlager-Lagerbock (2×7-Matrix)](figures/fig_e16_d10_lagerbock.png)

*Abbildung 15: E16 D10 — Stehlager/Lagerbock in allen 7 Tools, Basis und Variante (Achshöhe 30→34). [EIGENE ERKENNTNIS]*

![E16 D11 Evolventen-Stirnzahnrad (2×7-Matrix)](figures/fig_e16_d11_evolventenrad.png)

*Abbildung 16: E16 D11 — Evolventen-Stirnzahnrad aus der Evolventengleichung in allen 7 Tools, Basis N=15 und Variante N=17. [EIGENE ERKENNTNIS]*

![E16 D12 Klemmplatte mit Verrundungen und Fasen (2×7-Matrix)](figures/fig_e16_d12_klemmplatte.png)

*Abbildung 17: E16 D12 — Verrundete Klemmplatte mit Bohrungsfasen in allen 7 Tools, Basis R=3 und Variante R=4. [EIGENE ERKENNTNIS]*

### 4.15 N1 — Schichtweise Druckbarkeitsanalyse (virtueller Slicer)
**[EIGENE ERKENNTNIS]** Die binäre Proxy-Metrik `printable` (Overhang-Flächenanteil, Wanddicke)
sagt nichts über Stützbedarf im konkreten Druckaufbau. Für alle 63 Basis-STLs der E16-Bauteile
D4–D12 (7 Tools) wurden daher horizontale Schnitte im Abstand dz = 0,2 mm (Raster 0,25 mm)
ausgewertet: Auflagefläche der ersten Schicht, nicht gestützte Fläche je Schicht (Material weiter
als dz von der Schicht darunter entfernt, also >45°-Überhang), getrennt nach echten Überhängen
(Gestaltradius ≥5 mm) und Brücken (<5 mm), sowie Dünnwandanteil (<1,0 mm per morphologischem
Öffnen). Das ist ein Proxy ohne G-Code und ohne echten Slicer (`[ANNAHME]` für die
Druckbarkeitsdeutung). Ergebnis: **D4, D5, D7, D11 sind praktisch stützenfrei** (echte
Überhangfläche 0–0,4 mm²), **D12** hat nur 58–103 mm² Fasenauslauf (Brücke). **D6** (~1 282 mm²
obere Kappe) und **D10** (~504 mm² Gehäuseunterseite) sind Brücken. **D8 Wärmetauscher**
(2 516–2 524 mm²: obere Rohrplatte frei über dem Rohrbündel) und **D9 Flanschkupplung**
(1 374–1 419 mm²: oberer Flansch über dem Hub) enthalten dagegen echte Überhänge und sind im
Liegendruck ohne Stützen nicht druckbar — ein Befund, der weder aus `spec_ok` noch aus dem
bisherigen Proxy folgte. Die Auflagefläche der ersten Schicht liegt bei 1 155–3 678 mm²; implizite
Tools (xyzcadrs) liefern bis ~5 % kleinere Auflageflächen und bei D6 ~11 % weniger nicht gestützte
Fläche (Marching-Cubes-Auflösung 0,5 mm). Details: `docs/SLICER_VALIDATION.md`.

![N1 Schichtweise Druckbarkeitsanalyse (Überhänge, Brücken, Schichtprofile)](figures/fig_n1_slicer.png)

*Abbildung 18: N1 — nicht gestützte Fläche je Bauteil (Überhang rot, Brücke orange) und
Schichtflächenprofile von D8, D9, D6. [EIGENE ERKENNTNIS]*

### 4.16 E17 — Echte Mehrtteil-Baugruppen mit Kinematik und Funktionsprüfung
**[EIGENE ERKENNTNIS]** Auf die Frage nach „echten Aufbauten“ statt Einzelteilen wurden fünf
vollständige Maschinenbaugruppen als parametrische B-Rep-Modelle gebaut, je Zustand starr
platziert und **paarweise per exaktem Booleschem Schnitt (manifold3d) auf Interferenzen** geprüft;
dazu Kinematik- und Auslegungsrechnungen (`experiments/asm_*.py`, `experiments/assembly_engine.py`):

- **A1 Parallel-Schraubstock (13 Teile, 3 Zustände s=0/30/60 mm):** Grundkörper mit fester Backe
  und Spindelschutzrohr, bewegliche Backe, Mutter TR16×4, Spindel mit Bund und Handgriff,
  2 Führungsstangen, 2 Spannbacken mit V-Nuten, 4 M6-Schrauben; Kollisionsprüfung 0 Fehler;
  Gewindeumschlingung konstant 16 mm; selbsthemmend (5,20° < 6,84°), η = 0,426, ~6,7 kN bei 10 N·m.
- **A2 Schraubzwinge/F-Klemme (8 Mechanismusteile + Prüf-Werkstücke, 3 Zustände):** Schiene mit
  12 Rastlöchern (Teilung 20 mm), Gleitbügel mit Schienen-Slot, Spindel TR12×3 mit Kugelkopf und
  Schwenk-Druckplatte, Raststift; Grobverstellung + Feinspannung 0…206 mm; 0 Interferenzen;
  Spannkraft ~3,6 kN bei 4 N·m.
- **A3 Zweistufiges schrägverzahntes Getriebe (23 Teile, 12 Drehphasen):** m_n=2, β=15°, α=20°;
  z17→z35 (a=53,834 mm) und z19→z47 (a=68,328 mm), i = **5,093**; echte Evolventen-Helixzahnräder
  (transversales Profil aus der Evolventengleichung, lineare Rotation über die Breite, entgegengesetzte
  Hand, Backlash 0,08 mm), Gehäuse mit 3 Wänden/Bohrungen, Deckel, 3 Wellen, 6 Lager, 8 Schrauben;
  ε_α = 1,53/1,57 + ε_β = 0,58/0,58 → ε_tot = 2,11/2,15; in allen 12 Phasen 0 Interferenzen
  (Restkontakt der facettierten Zahnflanken ≤0,30 mm³, Toleranz 0,6 mm³).
- **A4 Schaltgetriebe 2 Gänge + Leerlauf (25 Teile, 6 Zustände):** Constant-mesh mit
  koaxialen Ein-/Abtriebswellen, Vorgelege x=39 mm, z15→z37, Vorgelege z17/z23 → Losräder
  z35/z29, Klauenmuffe mit 45°-Klauenzähnen (2 mm Eingriff / 1 mm Leerlauf-Freigang),
  Schaltgabel in Ringnut, Schaltstange in 3 Wandlagern; i1 = **5,078**, i2 = **3,110**;
  3 Schaltstellungen × 2 Drehphasen ohne Interferenz.
- **A5 Keilriemen-CVT (2 Kegelscheibenpaare, 12 Teile, 3 Stellungen):** α = 12,4°, Scheiben Ø120,
  Achsabstand 180 mm; zu r1 ∈ {32, 42, 50} wird r2 aus der exakten Riemenlängengleichung gelöst
  (L = 623,894 mm konstant) → r2 = {51,34; 42,00; 33,52}, i = r2/r1 = **1,604 / 1,000 / 0,670**
  (Spreizung 2,39), Verschiebungen ±2 mm, Riemenebenen-Versatz ≤0,15 mm, Umschlingung ≥167,7°,
  0 Interferenzen.

**[EIGENE ERKENNTNIS] Werkzeugvergleich E17:** In einem verifizierten Minimaltest je Tool
(docs/ASSEMBLY_TOOLS.md) zeigen FreeCAD (Part::Feature/App::Link/Placement + Assembly-WB),
CadQuery (cq.Assembly mit Namen/Farben/Constraint-API, STEP), build123d (Compound/Pos/STEP) und
SolidCraft (Komponenten + joint.create/motion.simulate/assembly.bom) echte Mehrteilfähigkeiten;
OpenSCAD kann nur STLs importieren/platzieren (keine Constraints/Kinematik), und xyzcadrs rendert
von zwei getrennten Boxen im selben Feld nur eine (kein Baugruppenkonzept). Die Baugruppen selbst
wurden daher auf einem eigenen deterministischen Assembly-Layer (CadQuery-B-Rep-Teile, Zustands-
Platzierung, manifold3d-Interferenz, analytische Kinematik) gebaut; OSHW-Pakete (BOM.csv,
Aufbauanleitung, CERN-OHL-S-2.0-Hinweis) liegen unter `hardware/`.

![E17 Schraubstock (2×2: drei Zustände und Explosion)](figures/fig_e17_vise.png)

*Abbildung 19: E17-A1 — Parallel-Schraubstock, 13 Teile, Kollisionsprüfung 0 Fehler. [EIGENE ERKENNTNIS]*

![E17 Schraubzwinge (2×2: Klemmfälle, Maximalöffnung, Explosion)](figures/fig_e17_clamp.png)

*Abbildung 20: E17-A2 — Schraubzwinge/F-Klemme mit Raststift und Kugelkopf-Spindel. [EIGENE ERKENNTNIS]*

![E17 schrägverzahntes Getriebe (2×2: Gesamt, innen θ=0°/20°, Explosion)](figures/fig_e17_gearbox.png)

*Abbildung 21: E17-A3 — zweistufiges Schrägzahnradgetriebe i=5,093, 23 Teile, 12 geprüfte Phasen. [EIGENE ERKENNTNIS]*

![E17 Schaltgetriebe (2×2: Gesamt und drei Schaltstellungen innen)](figures/fig_e17_shiftbox.png)

*Abbildung 22: E17-A4 — Schaltgetriebe mit Klauenkupplung, Gänge i=5,078 / 3,110 und Leerlauf. [EIGENE ERKENNTNIS]*

![E17 Keilriemen-CVT (2×2: Gesamt und drei Übersetzungsstellungen)](figures/fig_e17_cvt.png)

*Abbildung 23: E17-A5 — Keilriemen-CVT mit verschiebbaren Kegelscheiben, i=1,604…0,670 bei konstanter Riemenlänge. [EIGENE ERKENNTNIS]*

### 4.17 E18 — E17-Komponenten im 7-Tool-Vergleich: Wie erfolgreich bauen die Tools die Baugruppen?
**[EIGENE ERKENNTNIS]** Vier repräsentative Komponenten der E17-Baugruppen — Schraubstock-
Grundkörper (mehrachsige CSG-Bohrungen), schrägverzahntes Evolventenzahnrad z17, Schraubzwingen-
Schiene mit 12 Rastlöchern und CVT-Kegelscheibe — wurden in allen sieben Tools idiomatisch
nachgebaut und gegen die CadQuery-B-Rep-Referenz geprüft (Details: `docs/E18_E17_TOOL_MATRIX.md`,
Rohdaten: `experiments/results/e18_e17_matrix.json`).

| Bauteil | OpenSCAD | CadQuery | build123d | FreeCAD | SolidCraft | xyzcadrs | xyzcadrs+fuzzy |
|---|---|---|---|---|---|---|---|
| E1 Schraubstockkörper | ✓ 92,5 | ✓ 88,5 | ✓ 89,5 | ✓ 99,3 | ✓ 96,9 | ✓ 86,7 | ✓ 86,6 |
| E2 Schrägzahnrad z17 | ✓ 88,7 | ✓ 85,7 | ✓ 85,8 | ✓ 85,7 | ◐ 53,9 | ✓ 91,4 | ✓ 91,3 |
| E3 Schienenprofil | ✓ 92,2 | ✓ 87,1 | ✓ 88,3 | ✓ 98,3 | ✓ 95,9 | ✓ 87,3 | ✓ 87,2 |
| E4 CVT-Kegelscheibe | ✓ 86,2 | ✓ 86,2 | ✓ 86,2 | ✓ 100,0 | ✓ 89,5 | ✓ 83,3 | ✓ 83,0 |

*Erfolgsquote: 27/28 voll spezifikationskonform, 1/28 eingeschränkt, 0/28 Fehlschläge. ✓ = spezifikationskonform, ◐ = gebaut mit Abweichung.*

**Befunde:** Alle sieben Tools bauen alle vier Bauteile geometrisch korrekt; die einzige Abweichung
ist SolidCraft beim Schrägzahnrad (◐ 53,9): das native `gear.insert` erzeugt ein Stirnrad um die
Z-Achse (keine Helix-Option, kein Achsparameter). FreeCAD ist bei CSG-Bauteilen am schnellsten
(0,20–0,61 s) und erreicht den höchsten Durchschnitt (95,8 P.), SolidCraft ist am schnellsten im
Mittel (0,51 s, aber Feature-Abweichung), OpenSCAD liefert das Schrägzahnrad exakt über
`linear_extrude(twist=…)` mit Twist-Phasenkompensation (88,7 P.), und xyzcadrs (+fuzzyometry)
baut sogar das Evolventen-Schrägzahnrad als analytisches Feld in 1,0 s (Vol.err 0,025 %). CadQuery
und build123d liefern die exakten B-Rep-Referenzen (Vol.err ≤ 0,007 %), brauchen aber 305–543 MB RAM.

---

### 4.18 E19 — Parametrische Varianten der E17-Baugruppen und Wartbarkeitsbilanz
**[EIGENE ERKENNTNIS]** Alle fünf Baugruppen-Module wurden auf eine Parameterquelle umgestellt
(`DEFAULTS`/`PARAMS`, Umgebungs-JSON `ASM_<MECH>_PARAMS`, `ASM_VARIANT_SUFFIX`); alle
Teilquellen werden aus den Parametern erzeugt, `constraints()` prüft Parametersätze vor dem
Build. Die Nominalergebnisse aller fünf Baugruppen sind nach dem Umbau numerisch identisch zur
Baseline (Teilvolumina, Bounding-Box, Zustandsvolumen, Kinematik, Mechanik). In E19 wurde je
Baugruppe eine alternative Auslegung vollständig neu gebaut und mit exakter Boolescher
Interferenzprüfung validiert (`docs/E19_PARAM_VARIANTS.md`,
`experiments/results/e19_param_variants.json`):

| Variante | Änderung | Teile | Zustände | Interferenzen | VALIDATION |
|---|---|---|---|---|---|
| long | Schraubstock XL: Platte 200 mm, Öffnung 0…80 mm, Schutzrohr 80 mm | 13 | 3 | 0 | PASS |
| p25 | Schraubzwinge mit 25-mm-Rastteilung (10 Löcher) | 10 | 3 | 0 | PASS |
| z2 | Schaltgetriebe 17/35 · 19/33 · 25/27 (Achsabstand 39 mm) | 25 | 6 | 0 | PASS |
| a200 | CVT mit Achsabstand 200 mm, r1 = 34/44/54 mm | 12 | 3 | 0 | PASS |
| beta10 | Schräggetriebe β = 10°, Breiten B1/B2 = 20 mm, B3/B4 = 18 mm | 23 | 6 | 0 | PASS |

**Befunde:** Die parametrisierten Läufe deckten drei Fehler auf, die im Nominalbetrieb
unbemerkt blieben: die Spindelspitze ragte im XL-Schraubstock 3 mm in die Schutzrohr-Stirnwand
(→ neue Spitzenprüfung in `constraints()` von `asm_vise`), das Getriebe mit β = 10° verfehlte
mit 18-mm-Rädern die Zielüberdeckung ε_tot ≥ 2 (→ B1/B2 = 20 mm), und das Phasenkriterium
`ratio_ok` in `asm_gearbox` war vorzeichenfehlerbehaftet (doppelte Negation; im Nennbetrieb nur
bei θ = 0 wahr) und wurde korrigiert. Wartbarkeit (radon/AST, `docs/MAINTAINABILITY.md`):
Zahlenliteral-Überschuss der fünf `asm_*`-Module 512 → 302 (−41 %), Docstring-Quote 0–18 % →
32–100 %, LOC +61…+124; der radon-MI sinkt von 34–49 auf 21–31, weil Quelltext-Generatoren als
Komplexität zählen — alle Module bleiben Grade A.

### 4.19 E20 — Kompletter Schraubstock (13 Teile) in allen 7 Tools, mit Baugruppenprüfung
**[EIGENE ERKENNTNIS]** Die fünf E17-Baugruppen existierten bisher nur als CadQuery-B-Rep plus
eigenes Assembly-Layer; die sechs anderen Tools liefen nur im 2-Quader-Fähigkeitstest (E17) und
im Vergleich von vier Einzelkomponenten (E18). E20 schließt diese Lücke: alle 13 Teile des
Parallel-Schraubstocks (Grundkörper, bewegliche Backe, Mutter, Spindel, Handgriff, 2
Führungsstangen, 2 Spannbacken mit V-Nuten und Senkbohrungen, 4 Schrauben) wurden in allen sieben
Tools idiomatisch und mit vollem Detailgrad nachgebaut und gegen die B-Rep-Referenz geprüft; die
Baugruppe wurde je Tool mit den asm_vise-Posen in drei Zuständen (0/30/60 mm) montiert und exakt
(Boolescher Schnitt, manifold3d) auf Interferenzen geprüft (`docs/E20_VISE_ALL_TOOLS.md`,
`experiments/results/e20_vise_all_tools.json`):

| Tool | Ø Punkte (13 Teile) | Teile konform | Σ Zeit s | max RAM MB | Σ LOC | Baugruppe (3 Zustände) |
|---|---|---|---|---|---|---|
| FreeCAD | 98,7 | 13/13 | 3,7 | 92 | 93 | PASS |
| OpenSCAD | 94,2 | 13/13 | 8,1 | 76 | 83 | PASS |
| SolidCraft | 90,9 | 13/13 | 5,9 | 155 | 105 | PASS |
| build123d | 86,7 | 13/13 | 20,5 | 320 | 89 | PASS |
| CadQuery | 86,3 | 13/13 | 20,9 | 473 | 94 | PASS |
| xyzcadrs | 85,3 | 13/13 | 16,0 | 634 | 198 | FAIL (0,39 mm³) |
| xyzcadrs+fuzzyometry | 85,1 | 13/13 | 16,7 | 640 | 211 | FAIL (0,39 mm³) |

**Befunde:** 91/91 Teileläufe spezifikationskonform (exit 0, wasserdicht, 1 Körper, 100 %
Punktproben, Volumen in Toleranz, Bbox ≤ 1 mm). Fünf der sieben Werkzeuge bestehen die komplette
Baugruppenprüfung mit 0 Interferenzen; `xyzcadrs` (+fuzzyometry) bauen alle Teile korrekt, melden
beim exakten Schnitt aber `grundkoerper|mutter` mit 0,39 mm³ Überlappung, weil die Nominalspalte
zwischen Mutter (Ø30) und Muttertasche (Ø30,3) nur 0,15 mm beträgt und die implizite
Felddarstellung mit 0,35/0,15 mm Auflösung gerendert wurde (feinere Auflösung 0,2/0,1 mm: 12 s /
1,6 GB für den Grundkörper, Rest-Überlapp, OOM der Baugruppenprüfung in der 4-GB-Session —
zurückgenommen). FreeCAD ist auch über alle 13 Teile das schnellste und punktbeste Werkzeug,
OpenSCAD Zweiter; CadQuery/build123d liefern die exakten B-Rep-Referenzen brauchen aber 320–473 MB
und ~20 s Summe; SolidCraft setzt die Spannbacken-Profilskizze mit `solid.extrude` um (kein
rotierbarer Wedge). Die Baugruppe ist damit erstmals auch außerhalb der CadQuery-Referenz
vollständig und kollisionsfrei (5/7 Tools) gebaut — die verbleibende Einschränkung ist die
Auflösungsgrenze des Feldrenderers an 0,15-mm-Spalten, nicht die Teilegeometrie.

## 5. Diskussion

### 5.1 Hypothesenprüfung

| Hypothese | Verdikt | Evidenz (eigene Daten) |
|---|---|---|
| H1 B-Rep/CSG häufiger spec_ok als implizit | **teilweise gestützt** | B-Rep-Tools 23/30 vs. implizit 7/12; Modell konfundiert: DeepSeek implizit 5/6, GLM implizit 2/6. Bei starkem Modell verschwindet der Tool-Nachteil; bei GLM ist implizit deutlich schwächer. |
| H2 Reparatur-Loop verbessert Erfolg | **teilweise gestützt** | 30/42→35/42 (83 %), 5 verbessert, 0 verschlechtert, p=0,0625 (borderline); 7 Zellen erfolglos; 5 Syntax-Regressionen. |
| H3 Cheatsheets schließen Lücke bei unbekannten Tools | **gestützt** | E3 ohne Doku 0/6; mit Doku mehrere Erfolge; eigener Cheatsheet-Fehler senkte DeepSeek-Fuzzy von 3/3 auf 0/3, Korrektur hob es zurück. |
| H4 messbare Modellunterschiede | **gestützt** | 20/21 vs. 10/21 spec_ok; 2,3× Tokens, 6× Latenz; unterschiedliche Fehlertypen. |
| H5 Rollen-Pipeline besser, teurer; Reviewer begrenzt | **teilweise:** Qualitätsgewinn **widerlegt**, Kosten bestätigt, Reviewer mit Metriken besser | E4 10/12 = E1-Teilmenge 10/12; 4–6× Tokens; E5: 6/6 Defekte erkannt, ohne Metriken je 1 FP, mit Metriken 8/8 korrekt. |
| H6 Selbstbewertung überschätzt; Evidenz hilft | **qualifiziert gestützt** | E6: GLM bewertet fehlgeschlagenes Artefakt mit Konfidenz 72/88 als funktional; DeepSeek 4/6→6/6 mit Metriken, GLM 5/6→4/6 trotz Konfidenz 75→89. |
| H7 implizit wasserdicht, aber maßhaltig schwächer; fuzzy hilft bei Blends | **teilweise gestützt** | E7: implizit wasserdicht/deterministisch, ~1,4 % Volumenfehler; E1: xyzcadrs T1-Probe fail (Bohrung), Fuzzy GLM 0/3; Fuzzy-Vorteile (glatte Blends) in unseren maßhaltigen Aufgaben nicht messbar. |
| H8 Tool-Overhead unterscheidet sich | **gestützt, aber anders als erwartet** | FreeCAD 0,2 s (nicht langsam), CadQuery/build123d 1,6 s Import, Legacy-xyzcad 18 s; SolidCraft schnell, aber große API-Fläche und Halluzinationsrisiko. |
| H9 Einzellauf fragil; Temperatur wirkt | **teilweise gestützt** | E8: Binärerfolge stabil in Teilmenge, Probe-Genauigkeit variiert (0,64–0,95); Temperatur 0,2 vs. 0,8 ohne klaren Effekt. |
| H10 OSHW ohne Checkliste unvollständig | **qualifiziert** | T3 mit expliziter Checkliste 14/14 mit 8/8; E9 offener Brief: alle 4 Pakete 8/8, aber nur 2/4 geometrisch druckbar. |
| H11 Organik begünstigt implizit | **nicht getestet** | E10 wurde aus Zeitgründen nicht durchgeführt; offene Frage. |

*Tabelle 2: Hypothesen und Verdikte. [EIGENE ERKENNTNIS]*

### 5.2 Was gut funktionierte
**[EIGENE ERKENNTNIS]** (1) **Deterministische Probes** waren der wichtigste Qualitätssprung:
Sie deckten Fehler auf, die Build und Bounding-Box nicht sehen (Ringwand durch zu lange Bohrung,
falsche Lochpositionen, fehlende Dome) und entlarvten unseren eigenen Cheatsheet-Fehler.
(2) **Cheatsheets** ermöglichten unbekannten Tools (SolidCraft, xyzcadrs, fuzzyometry)
überhaupt erst reproduzierbare Läufe. (3) **DeepSeek** löste 20/21 Aufgaben präzise und
profitierte von Reasoning; (4) **B-Rep-Tools** (OpenSCAD, CadQuery, FreeCAD, build123d) lieferten
mit beiden Modellen die robustesten Geometrien; (5) der **Reparatur-Loop** rettete 5 Zellen und
erzeugte keine dauerhaften Verschlechterungen; (6) die **OSHW-Checkliste** führte zu 100 %
vollständigen Paketen; (7) der **OOM-Guard** und die Protokollierung machten den Batch stabil
(max. 468 MB RSS beobachtet, keine OOM-Kills).

### 5.3 Was schlecht funktionierte und warum
**[EIGENE ERKENNTNIS]** (1) **GLM** scheiterte überwiegend an räumlich-dimensionaler Semantik
(Rotation, Zentrierung, Top-Face-Booleans, unendliche Zylinder), nicht an Syntax; die Aufgaben
mit präzisen 3D-Koordinaten (T1) waren am schwersten. (2) **Rollen-Pipeline** erhöhte Tokens um
das 4–6-Fache ohne messbaren Qualitätsgewinn; der Spec-Engineer-Plan und der LLM-Reviewer
ersetzten keine deterministische Prüfung, und der Reviewer produzierte ohne Metriken sowohl
False Positives als auch `unknown`. (3) **Selbstbewertungen** waren ohne Evidenz überschätzt.
(4) **Tool-API-Halluzinationen** traten besonders bei SolidCraft und ohne Cheatsheet auf;
(5) **implizite Felder** sind schnell wasserdicht, aber auflösungsabhängig (~1,4 % Volumenfehler)
und ihre Booleschen Regeln (SDF-Vorzeichen, `min/max`, `r>0`) sind fehleranfällig – auch für
menschliche Autoren von Cheatsheets. (6) **Token-Budgets** können Reasoning-Modelle systematisch
verzerren, wenn sie nicht explizit kontrolliert werden.

### 5.4 Warum: Mechanistische Einordnung
**[EIGENE ERKENNTNIS]** Die Ergebnisse passen zu drei Mechanismen: (a) **Reasoning-Kapazität**
für mehrstufige räumliche Constraints (DeepSeek investiert 2–19k Reasoning-Tokens, was sich in
höherer Präzision niederschlägt); (b) **API-Vertrautheit**: Ohne Cheatsheet raten Modelle
Methodennamen und Signaturen, was zu `AttributeError`/`NameError` führt; mit Cheatsheet sinkt
diese Fehlerklasse, aber semantische Fehler bleiben; (c) **Verifikationslücke**: LLMs können
Geometrie nicht zuverlässig „sehen“; deterministische Probes schließen diese Lücke, während
Sprach-Reviews ohne Messdaten unkalibriert bleiben. **[RECHERCHE]** Das deckt sich mit Befunden,
dass CAD-Code-Verifikation und Tool-Augmentation zentral sind [alrashedy2024cadcodeverify;
mallis2024cadassistant; wu2026itercad] und dass LLM-Konfidenz oft miscalibriert ist
[yang2024verbalized; chhikara2025confidencegap].

### 5.5 OSHW-Implikationen
**[EIGENE ERKENNTNIS]** Die OSHW-Definition verlangt mehr als Geometrie
[oshwa_definition; bonvoisin2020standardisation]. In unseren T3-Läufen erfüllten alle Modelle die
explizite 8-Punkte-Checkliste, sobald sie im Prompt stand; ohne explizite Nennung (offener Brief)
blieb die Dokumentation zwar meist gut, aber die Geometrie/Druckbarkeit variierte stärker. Für
die Praxis heißt das: **Lizenz, BOM, Bauanleitung und Quellen müssen als Akzeptanzkriterien
spezifiziert und geprüft werden**, nicht als optionale Höflichkeit. Ein physischer Drucktest und
eine rechtliche Lizenzprüfung bleiben menschliche Aufgaben.

### 5.6 Kritik des eigenen Vorgehens (Red Team)
**[EIGENE ERKENNTNIS]** Die von R6 eingeholte Kritik (`docs/CRITIC_REVIEW.md`) und unsere eigene
Analyse nennen dieselben Hauptrisiken: kleine Stichprobe, Selektions-/Reporting-Bias durch
erfolgreiche Läufe, Konfundierung von Modell und Tool, handgewählte Probes, fehlender
Slicer-/Drucktest, LLM-als-Richter, Cheatsheet-Fehler und Token-Budget-Rescue. Wir haben darauf
reagiert: alle Fehlschläge bleiben im Datensatz, v1/v2- und b0/b32k-Läufe sind getrennt
dokumentiert, die Primäranalyse ist explizit definiert, und die Grenzen werden hier benannt.
**[EIGENE ERKENNTNIS]** Eine ehrliche Schwäche bleibt: Die Aufgaben sind synthetisch und
maßhaltig; echte OSHW-Projekte enthalten Toleranzen, Normteile, Montage, Materialwahl und
Belastungstests, die wir nicht abbilden.

### 5.7 Antworten auf die Red-Team-Kritik (R6)
**[EIGENE ERKENNTNIS]** Die beiden Critic-Gutachten (`docs/CRITIC_REVIEW.md`) wurden eingeholt,
nachdem die Ergebnisse vorlagen; ihre Hauptpunkte und unsere Konsequenzen:

| Kritikpunkt | Reaktion in dieser Arbeit |
|---|---|
| **P1 Rescue-/Cheatsheet-Konfundierung:** 20/21 vs. 10/21 sei „gemischt“; GLM-v2-Reruns fehlten angeblich. | GLM-v2-Reruns **wurden durchgeführt** (GLM Fuzzy v2: 0/3; T1 0.955 Probe-Acc., T2 0.879, T3 Volumenfehler). Zusätzlich berichten wir die Drei-Regel-Sensitivitätstabelle (Erstlauf 14/21 vs. 10/21; v2 ohne Rescue 17/21 vs. 10/21; primär 20/21 vs. 10/21). F1 wird als „Richtung stabil, Effektgröße auswertungsabhängig“ formuliert. |
| **P2 E2 nicht signifikant (p=0,0625); Syntax-Regressionen kaschiert.** | Text angepasst: „kein signifikanter Nachweis auf α=0,05, Richtungshinweis“; 5 Build-Regressionen baubar→syntax explizit genannt; 7 erfolglose Zellen mit bis zu >20k Tokens dokumentiert. |
| **P3 E5/E6/E9 zu klein, E9-Judge-Bias mit Qualitätsdifferenz konfundiert.** | Alle drei als explorativ markiert; Wilson-KI-Hinweis bei E5 ergänzt; E6-Aussage auf „Hinweis, modellabhängig“ abgeschwächt; E9-Judge-Divergenz als Beobachtung bezeichnet, die mit objektiv schlechterer GLM-Qualität konfundiert ist (dafür sprechen die deterministischen Metriken). |
| **P4 E3 kein kontrollierter A/B-Test, n=6; Wilson-KI bis 46 %.** | Explizit in 4.4 ergänzt; Aussage als „starker Hinweis“ statt „entscheidend“; kontrollierter A/B-Test als Folgeexperiment. |
| **P5 E4-Vergleich unfair (Pipeline+Reparatur vs. Single-Shot); Richtungswechsel fehlen.** | Vergleich mit E2-Teilmenge ergänzt: E2 11/12 bei Median 3 835 Tokens vs. E4 10/12 bei 14 391 Tokens; die zwei Richtungswechsel (GLM OpenSCAD T1 fail→pass, T2 pass→fail) sind genannt; Reviewer-Beitrag nicht isoliert (Folgeexperiment: Pipeline ohne Reviewer). |
| **P6 OSH-Score ist geometrie-blind; nicht bauendes Paket erhält 8/8.** | OSH-Score als **Doku-Compliance-Score** relabelt; E9 zeigt 4×8/8 bei nur 2/4 druckbaren Teilen; Empfehlung: kombiniertes Kriterium `spec_ok ∧ docs=8` bzw. Geometrie-Gate. |
| **P7 Probes handgewählt, Grenzfälle; Probe-Acc als Kontinuum berichten.** | Ergänzt: 9/12 nicht-spec-konforme E1-Zellen haben probe_acc ≥0,88 (meist 21/22), d. h. lokalisierte Einzelprobe-Fehler; Beispiele (Bohrung schneidet Ring, verschobener Slot, fehlender Boden) sind im Code verifiziert, aber systematischeres Sampling/STEP-Metrologie bleibt offen. |
| **P8 E7 trivial, LOC nicht vergleichbar; Legacy-RSS.** | LOC-Einschränkung und trivial-Geometrie explizit; exakte Peak-RSS (Legacy 724 MB im Erstlauf) ergänzt; T2-Referenz-Mikrobenchmark als Folgeexperiment. |
| **P9 E8 n=3, Temperatur überinterpretiert.** | Temperaturaussage auf „kein nachweisbarer Effekt bei n=3“ abgeschwächt; Probe-Varianz als belastbarer Teilbefund. |
| **P10/P11/P12 Integrität, Slicer, reale OSH-Projekte.** | Sensitivitätstabelle und OSH-Relabel sind umgesetzt; Slicer-Validierung (PrusaSlicer/Cura headless), reale OSH-Aufgaben und systematische Probes sind als N1/N2/N8 in Abschnitt 7 aufgenommen. |

**[EIGENE ERKENNTNIS]** Die Kritik hat die Darstellung geschärft: Wir behaupten nicht mehr, dass
Rollen oder Reparatur-Loop „wirken“, sondern berichten Effektgrößen mit Unsicherheit und die
Bedingungen, unter denen sie gelten. Die belastbarsten Teile bleiben die qualitativen
Fehlermechanismen (F3), der Token-Budget-Befund (F4), die Cheatsheet-Validierungslektion (F6),
der Tool-Floor-Test (F9) und der OOM-Prozess (F12).

---

## 6. Empfehlungen für einen optimalen KI-CAD-Prozess

**[EIGENE ERKENNTNIS]** Aus den Daten folgern wir diesen Prozess (jede Empfehlung mit Evidenz):

1. **Spezifikation maschinenprüfbar machen.** Koordinaten, Maße, Toleranzen, Durchgänge,
   Einzelkörper und Akzeptanz-Probes explizit angeben; mehrdeutige Formulierungen vermeiden
   („Bohrung durch die Platte“ nicht „durch das Bauteil“). Evidenz: 10/12 E1-Fehlschläge waren
   Geometrie-/Probe-Fehler bei erfolgreichem Build.
2. **Cheatsheets versionieren und semantisch testen.** Jedes Snippet mit Referenzgeometrie und
   Probes prüfen, nicht nur ausführen. Evidenz: E3 0/6 ohne Doku; eigener `min/max`-Fehler.
3. **Modell nach Aufgabe wählen.** Für maßhaltige Mehrfachfeatures ein Reasoning-Modell
   einsetzen (DeepSeek 20/21), für einfache Aufgaben ein schnelles Modell (GLM, 3,6 s Median);
   Token-Budget groß genug (≥32768 bei Reasoning), Latenz/Kosten einkalkulieren.
4. **Tool nach Modell und Aufgabe wählen.** B-Rep/CSG (OpenSCAD, CadQuery, FreeCAD, build123d)
   für präzise Maße und kleine Modelle; SolidCraft für schnelle native Parametrik mit MCP/Agent,
   aber API-Fläche beachten; xyzcadrs(+fuzzyometry) für implizite/glatte Formen mit erfahrenem
   Modell und validiertem Cheatsheet. Tool-Overhead ist klein gegenüber Modell-Latenz.
5. **Deterministischen Loop einbauen.** 1–3 Reparaturrunden mit Compilerlog + konkreten
   Probe-Koordinaten und Metriken; bei wiederholtem Scheitern Strategie wechseln (anderes Tool
   oder Spezifikation präzisieren); Syntax-Regressionen durch erneutes Bauen erkennen.
6. **Rollen sparsam und artefaktbasiert einsetzen.** Spec Engineer/Reviewer/OSH Auditor liefern
   Struktur und Checklisten, aber keinen Ersatz für den Validator; Reviewer immer mit Rohmetriken
   füttern; Rollen-Pipeline nur, wenn Dokumentation/Compliance im Vordergrund steht (Kosten 4–6×).
7. **OSHW-Paket als Akzeptanzkriterium.** LICENSE (SPDX, z. B. CERN-OHL-S-2.0), README mit Zweck/
   Druckparametern/Build-Anleitung/Autor, BOM.csv, Quellen; deterministisch prüfen; offene Pakete
   nicht als „fertig“ deklarieren.
8. **Infrastruktur absichern.** OOM-Guard (Prozessgruppe, RSS-Cap, `oom_score_adj`), Checkpoints/
   Resume, feste Versionen, Sentinel-Parser, Provenienz-Tags, verifizierte Referenzen; Batches in
   Slurm-Session mit bekanntem Speicherlimit.
9. **Menschliche Endprüfung.** Slicer-Prüfung und physischer Drucktest für Geometrie/Stabilität;
   Lizenz- und Sicherheitsprüfung für OSHW; bei sicherheitskritischen Bauteilen zusätzlich
   Ingenieurprüfung.
10. **Tool-Wahl nach Disziplin.** Für maßhaltige Mechanik- und Elektronikteile sind
    B-Rep/CSG-Tools (FreeCAD, OpenSCAD, SolidCraft, build123d, CadQuery) klar überlegen; für
    organische/freiformige Bauteile mit glatten Übergängen sind implizite SDF-Tools (xyzcadrs,
    xyzcadrs+fuzzyometry) die erste Wahl – mit Abstrichen bei Code-Aufwand und Volumenfehler.

---

## 7. Limitationen und weitere Experimente

**[EIGENE ERKENNTNIS]** Limitationen: (L1) n=42 Zellen, 3 Aufgaben, 2 Modelle, ein Temperatur-
Default; (L2) keine physischen Drucke/Slicer; Probes sind Stichprobenpunkte, keine vollständige
Metrologie; (L3) Aufgaben synthetisch und maßhaltig, keine Baugruppen/Gewinde/Snap-Fits/Organik;
(L4) Cheatsheet-Fehler und Token-Budget-Rescue dokumentiert, aber v2/b32k verändern die
Stichprobe; (L5) LLM-Reviews/Judges selbst unsicher; (L6) nur Code-Generierung, keine
Tool-Call-Agenten oder Trainingsanpassung; (L7) Generalisierung auf andere Modelle/Tools nicht
belegt; (L8) OSHW-Score grob, keine Rechtsprüfung; (L9) Messung von Overhang/Wanddicke nur
indikativ. (L10) E11/E12 sind kleine Referenzstichproben (ein Werkstück je Disziplin, 7+7 LLM-Zellen, keine Repeats).

**[EIGENE ERKENNTNIS]** Weitere Experimente (Nachhaken):
(N1) Slicer- und Druckvalidierung (PrusaSlicer/Cura headless, Filament/Zeit/Fehler) für 
erfolgreiche und grenzwertige Teile; Vergleich mit Overhang-/Wanddicke-Metriken.
(N2) Größere, vortestgepowerte Studie mit mehr Repeats, Temperaturen/Seeds, mehr Aufgaben
(Organik/E10, Baugruppen, Gewinde, Snap-Fits) und mehr Modellen.
(N3) Tool-Call-Agenten (z. B. CAD-Assistant-Stil mit FreeCAD-Python/MCP) vs. reine
Code-Generierung; Vision-Feedback aus gerenderten Ansichten.
(N4) Reviewer mit Bild-/Slice-Evidenz; Kalibrierung von Konfidenz und aktives Nachfragen bei
Mehrdeutigkeit.
(N5) Fine-Tuning/Prompt-Optimierung für GLM auf T1-Fehlermuster (Koordinatensystem-Checklisten,
Selbsttests); Kosten-Nutzen-Analyse.
(N6) Speicher-/Performance-Profiling hochauflösender impliziter Felder und Stress-Test des
OOM-Guards; nachhaltige Energie-/Kostenbetrachtung.
(N7) Usability-/OSHW-Community-Studie: Nachbaubarkeit, Lizenzverständlichkeit, Wartbarkeit.
(N8) Formale Spezifikationssprache mit automatisch generierten Probes (z. B. STEP/Feature-Checks)
statt handgewählter Punkte.

---

## 8. Conclusion

**[EIGENE ERKENNTNIS]** KI kann heute mit einem starken Reasoning-Modell (DeepSeek-V4.1-Flash)
zuverlässig druckbare, maßhaltige 3D-Bauteile aus präzisen Spezifikationen erzeugen: 20/21
Aufgaben bestanden die deterministische Prüfung, über sechs sehr unterschiedliche CAD-Tools
hinweg. Das schwächere Modell (GLM-5.3-Flash) erreichte 10/21; seine Fehler waren fast immer
semantisch-geometrisch und wurden von Probes, nicht von Compilern gefunden. Die Tool-Wahl ist
zweitrangig gegenüber Modellfähigkeit und Dokumentationsqualität: Mit verifizierten Cheatsheets
sind B-Rep-, CSG- und implizite Tools alle nutzbar; ohne Cheatsheet fielen unbekanntere Tools
auf 0/6. Ein deterministischer Reparatur-Loop hilft moderat (30→35/42), eine Rollen-Pipeline
kostet viel und brachte in unserer Stichprobe keinen Qualitätsgewinn; LLM-Reviews und
Selbstbewertungen sind ohne Messdaten unkalibriert. OSHW-Pakete sind mit expliziter Checkliste
vollständig, aber ohne physischen Druck- und Rechtscheck bleibt die Verantwortung beim Menschen.

**[EIGENE ERKENNTNIS]** Der „optimale“ Prozess ist daher kein einzelner Prompt und kein
Rollen-Theater, sondern eine **verifikationsgetriebene Schleife**: präzise Spezifikation →
semantisch getestetes Cheatsheet → Code-Generierung mit ausreichendem Token-Budget →
deterministischer Build/Probe-Validator → maximal 3 gezielte Reparaturen → OSHW-Checkliste →
Slicer-/Drucktest. Diese Arbeit liefert dafür offene Aufgaben, Referenzimplementierungen,
Metriken, Rohdaten und einen erprobten OOM-Prozess; die größten offenen Fragen sind physische
Druckvalidierung, Organik-/Baugruppen-Aufgaben und die Skalierung auf mehr Modelle und Aufgaben.

---

## 9. Literatur- und Quellenverzeichnis (verifiziert)

Die vollständige, maschinenlesbare Fassung mit Prüfstatus (arXiv-API, OpenAlex, HTTP) liegt in
`literature/references.json`; die BibTeX-Fassung in `literature/BIBLIOGRAPHY.bib`. Alle unten
genannten arXiv-IDs, DOIs und URLs wurden am 21.12.2026 abgerufen/geprüft.

### 9.1 Peer-reviewte Arbeiten und Preprints [RECHERCHE]
- **[zhang2025llmcadsurvey]** Licheng Zhang, Bach Le, Naveed Akhtar, Siew-Kei Lam, et al. (2025). *Large Language Models for Computer-Aided Design: A Survey.* ACM Computing Surveys. arXiv:2505.08137. DOI: 10.1145/3787499.
- **[alrashedy2024cadcodeverify]** Kamel Alrashedy, Pradyumna Tambwekar, Zulfiqar Zaidi, Megan Langwasser, et al. (2024). *Generating CAD Code with Vision-Language Models for 3D Designs.* ICLR. arXiv:2410.05340.
- **[xie2025texttocadquery]** Haoyang Xie, Feng Ju (2025). *Text-to-CadQuery: Automating CAD Model Generation from Text with Scalable Large Language Models.* IEEE T-ASE. arXiv:2505.06507. DOI: 10.1109/TASE.2026.3756050.
- **[doris2025cadcoder]** Anna C. Doris, Md Ferdous Alam, Amin Heyrani Nobari, Faez Ahmed (2025). *CAD-Coder: An Open-Source Vision-Language Model for Computer-Aided Design Code Generation.* ASME IDETC/CIE. arXiv:2505.14646. DOI: 10.1115/DETC2025-169758.
- **[rukhovich2024cadrecode]** Danila Rukhovich, Elona Dupont, Dimitrios Mallis, Kseniya Cherenkova, et al. (2024). *CAD-Recode: Reverse Engineering CAD Code from Point Clouds.* ICCV 2025. arXiv:2412.14042. DOI: 10.1109/ICCV51701.2025.00914.
- **[khan2024text2cad]** Mohammad Sadil Khan, Sankalp Sinha, Talha Uddin Sheikh, Didier Stricker, et al. (2024). *Text2CAD: Generating Sequential CAD Models from Beginner-to-Expert Level Text Prompts.* arXiv:2409.17106.
- **[mallis2024cadassistant]** Dimitrios Mallis, Ahmet Serdar Karadeniz, Sebastian Cavada, Danila Rukhovich, et al. (2024). *CAD-Assistant: Tool-Augmented VLLMs as Generic CAD Task Solvers.* ICCV 2025. arXiv:2412.13810. DOI: 10.1109/ICCV51701.2025.00684.
- **[yuan2025cadeditor]** Yu Yuan, Shizhao Sun, Qi Liu, Jiang Bian (2025). *CAD-Editor: A Locate-then-Infill Framework with Automated Training Data Synthesis for Text-Based CAD Editing.* ICML 2025. arXiv:2502.03997.
- **[wu2026itercad]** Yuchuan Wu, Ke Niu, Haiyang Yu, Zhuofan Chen, et al. (2026). *IterCAD: Iterative Program Repair for CAD Code Generation from Orthographic Views.* ACM MM. arXiv:2608.24020. DOI: 10.1145/3767308.3836503.
- **[preintner2025evocad]** Tobias Preintner, Weixuan Yuan, Adrian König, Thomas Bäck, et al. (2025). *EvoCAD: Evolutionary CAD Code Generation with Vision Language Models.* IEEE ICTAI. arXiv:2510.11631. DOI: 10.1109/ICTAI66417.2025.00075.
- **[zheng2026relicad]** Peng Zheng, Xintong Dong, Chuanyang Li, Jiaxin Jing, et al. (2026). *ReliCAD: From Uncertain LLM Generation to Reliable Parametric CAD Modeling.* arXiv:2609.22325.
- **[du2024blenderllm]** Yuhao Du, et al. (2024). *BlenderLLM: Training Large Language Models for Computer-Aided Design with Self-improvement.* arXiv:2412.14203.
- **[wang2026text2cadbench]** Liang Wang, Heng Meng, Zekai Xiang, Jin Liu, et al. (2026). *Text2CAD-Bench: A Benchmark for LLM-based Text-to-Parametric CAD Generation.* arXiv:2605.18430.
- **[wu2021deepcad]** Rundi Wu, Chang Xiao, Changxi Zheng (2021). *DeepCAD: A Deep Generative Network for Computer-Aided Design Models.* ICCV 2021. arXiv:2105.09492. DOI: 10.1109/ICCV48922.2021.00670.
- **[madaan2023selfrefine]** Aman Madaan, Niket Tandon, Prakhar Gupta, Skyler Hallinan, et al. (2023). *Self-Refine: Iterative Refinement with Self-Feedback.* NeurIPS. arXiv:2303.17651.
- **[chen2023selfdebug]** Xinyun Chen, Maxwell Lin, Nathanael Schärli, Denny Zhou (2023). *Teaching Large Language Models to Self-Debug.* ICLR. arXiv:2304.05128.
- **[hong2023metagpt]** Sirui Hong, Mingchen Zhuge, Jiaqi Chen, Xiawu Zheng, et al. (2023). *MetaGPT: Meta Programming for A Multi-Agent Collaborative Framework.* ICLR. arXiv:2308.00352.
- **[qian2023chatdev]** Chen Qian, Wei Liu, Hongzhang Liu, Nuo Chen, et al. (2023). *ChatDev: Communicative Agents for Software Development.* ACL 2024. arXiv:2307.07924. DOI: 10.18653/v1/2024.acl-long.810.
- **[gonzalez2024openscad]** J. Felipe Gonzalez, Thomas Pietrzak, Audrey Girouard, Géry Casiez (2024). *Understanding the Challenges of OpenSCAD Users for 3D Printing.* CHI 2024. arXiv:2408.01796. DOI: 10.1145/3613904.3642566.
- **[gonzalez2024parametric]** J. Felipe Gonzalez, Thomas Pietrzak, Audrey Girouard, Géry Casiez (2024). *Facilitating the Parametric Definition of Geometric Properties in Programming-Based CAD.* UIST 2024. arXiv:2408.01815. DOI: 10.1145/3654777.3676417.
- **[gonzalez2024bidirectional]** J. Felipe Gonzalez, Danny Kieken, Thomas Pietrzak, Audrey Girouard (2024). *Introducing Bidirectional Programming in Constructive Solid Geometry-Based CAD.* SUI 2024. arXiv:2408.01801. DOI: 10.1145/3607822.3614521.
- **[fudos2020printability]** Ioannis Fudos, Margarita Ntousia, Vasiliki Stamati, Paschalis Charalampous, et al. (2020). *A Characterization of 3D Printability.* Computer-Aided Design and Applications. arXiv:2010.12930. DOI: 10.14733/cadaps.2021.1279-1295.
- **[bonvoisin2020standardisation]** Jérémy Bonvoisin, Jenny Molloy, Martin Haeuer, Tobias Wenzel (2020). *Standardisation of practices in Open Source Hardware.* Journal of Open Hardware 4(1):2. arXiv:2004.07143. DOI: 10.5334/joh.22.
- **[yang2024verbalized]** Daniel Yang, Yao-Hung Hubert Tsai, Makoto Yamada (2024). *On Verbalized Confidence Scores for LLMs.* arXiv:2412.14737.
- **[chhikara2025confidencegap]** Prateek Chhikara (2025). *Mind the Confidence Gap: Overconfidence, Calibration, and Distractor Effects in Large Language Models.* TMLR. arXiv:2502.11028.

### 9.2 Software und Dokumentation [RECHERCHE]
- **[openscad2021]** OpenSCAD 2021.01 — The Programmers Solid 3D CAD Modeller. https://openscad.org/, https://github.com/openscad/openscad
- **[cadquery2026]** CadQuery 2.8.0 — A Python parametric CAD scripting framework based on OCCT. https://github.com/CadQuery/cadquery, https://cadquery.readthedocs.io/
- **[build123d2026]** build123d 0.15.0 — A Python CAD programming library. https://github.com/build123d/build123d, DOI: 10.5281/zenodo.14872323
- **[freecad2026]** FreeCAD 1.1.3 — open-source parametric 3D modeler. https://github.com/FreeCAD/FreeCAD, https://www.freecad.org/
- **[solidcraft2026]** SolidCraft 0.68.0 — open-source parametric 3D CAD (Rust, headless CLI + Python client). https://github.com/tangency-labs/solidcraft, https://docs.solidcraft.io/
- **[solidcraftpythonapi2026]** SolidCraft Python API design notes and benchmark (docs/python-api.md). https://github.com/tangency-labs/solidcraft/blob/main/docs/python-api.md
- **[xyzcad2024]** xyzCad 0.7.3 — implicit surface functional CAD. https://github.com/TheTesla/xyzcad, https://pypi.org/project/xyzcad/
- **[xyzcadrs2026]** xyzcadrs 0.4.1 — functional/implicit CAD in Rust with Python bindings. https://pypi.org/project/xyzcadrs/
- **[fuzzyometry2026]** Fuzzyometry 0.0.11 — SDF library for xyzcad. https://github.com/TheTesla/Fuzzyometry, https://pypi.org/project/fuzzyometry/
- **[trimesh2026]** trimesh 5.2.5 — Python library for loading and using triangular meshes. https://trimesh.org/, https://github.com/mikedh/trimesh

### 9.3 Standards und Primärdefinitionen [RECHERCHE]
- **[oshwa_definition]** Open Source Hardware Association: Open Source Hardware Definition. https://oshwa.org/definition/
- **[cern_ohl_v2]** CERN Open Hardware Licence Version 2 (CERN-OHL-S/W/P). https://ohwr.org/cernohl/

---

## 10. Anhang: Reproduzierbarkeit und Projektartefakte

**[EIGENE ERKENNTNIS]** Alle Rohdaten, Prompts, Antworten, generierten Dateien, Build-Logs und
Metriken liegen unter `/home/shelmert/ai-cad-lab`:
- `experiments/results/runs.jsonl` (append-only; alle E1/E2/E3/E4/E8-Läufe),
  `microbench.json`, `e5_reviewer_audit.json`, `e6_self_assessment.json`, `e9_open_brief.json`;
- `docs/RESULTS.md` (automatisch generierte Tabellen), `docs/FINDINGS.md`, `docs/CRITIC_REVIEW.md`;
- `experiments/tasks.json`, `experiments/tools.json`, `experiments/harness.py`,
  `experiments/validate.py`, `experiments/oom_guard.py`, `experiments/run_experiment.py`,
  `experiments/run_roles.py`, `experiments/audit_llm.py`, `experiments/open_brief.py`,
  `experiments/microbench.py`, `experiments/verify_refs.py`;
- `experiments/reference/` (Referenzimplementierungen), `experiments/runs/` (pro Run),
  `experiments/defects/` (E5), `experiments/microbench/` (E7);
- `publication/figures/*.png` (Vergleichsbilder, erzeugt mit `experiments/render_figures.py` bzw.
  `experiments/render_complex_figures.py`), `docs/VISUAL_ANALYSIS.md` (visuelle Auswertung und Bewertung);
- `experiments/complex_benchmark.py` (E11-Referenzmodelle aller 7 Tools), `experiments/analyze_complex.py`,
  `experiments/results/complex_benchmark.json`, `experiments/results/complex_summary.json`,
  `docs/COMPLEX_BENCHMARK.md`;
- `experiments/run_complex_llm.py` (E12), `experiments/analyze_complex_llm.py`,
  `experiments/llm_complex/` (14 Zellen: Prompt, Antwort, generierter Code, Build-Log/Validierung),
  `experiments/results/complex_llm.jsonl`, `docs/COMPLEX_LLM.md`;
- `agents/roles/*.md`, `tools/cheatsheets/*.md`, `literature/references.json`,
  `literature/BIBLIOGRAPHY.bib`, `logs/GOAL_LOG.md`.
Wiederholung (Beispiele):
```bash
cd ~/ai-cad-lab
.venv/bin/python experiments/run_experiment.py --exp E1 --resume --workers 2
.venv/bin/python experiments/run_experiment.py --exp E2 --resume --workers 2 --max-repairs 3
.venv/bin/python experiments/run_roles.py --resume --workers 2
.venv/bin/python experiments/audit_llm.py --exp E5
.venv/bin/python experiments/audit_llm.py --exp E6 --n 6
.venv/bin/python experiments/microbench.py
.venv/bin/python experiments/analyze.py
.venv/bin/python experiments/verify_refs.py
xvfb-run -a .venv/bin/python experiments/render_figures.py   # Vergleichsbilder (VTK offscreen)
xvfb-run -a .venv/bin/python experiments/render_complex_figures.py  # E11-Bilder
.venv/bin/python experiments/run_complex_llm.py --stage generate  # E12 Modellaufrufe (Login-Shell)
gpu run --wait -g 0 -t 10m .venv/bin/python experiments/run_complex_llm.py --stage build
.venv/bin/python experiments/analyze_complex_llm.py
xvfb-run -a .venv/bin/python experiments/render_e12_figure.py
```
Für Batch-Läufe wurde die Slurm-Session `3001` (`srun --jobid 3001 --overlap`,
`SLURM_MEM_PER_NODE=17425`) mit 2–3 Workern genutzt; jeder Tool-Lauf lief über den OOM-Guard.
**[EIGENE ERKENNTNIS]** Die zwölf Goal-Checkpoints in `logs/GOAL_LOG.md` dokumentieren die
Strategieänderungen (Token-Budget, Cheatsheet-v2, OOM-Guard, E6-Reduktion, Publikationsphase).
