# Experimentplan

## Faktoren
- **Modelle (2):** `glm` = glm-5.3-flash, `deepseek` = deepseek-v4.1-flash-1214.
- **Tools (7 im Vollmatrix + Legacy):**
  `openscad`, `cadquery`, `build123d`, `freecad`, `solidcraft`, `xyzcadrs`,
  `xyzcadrs_fuzzyometry`; `xyzcad` nur Mikrobenchmark.
- **Aufgaben (3):**
  - `T1_rohrhalter` — Mechanik/Wandhalterung (Platte, Ring, 2 Bohrungen); Probes/Bbox/Volumen.
  - `T2_gehaeuse` — Elektronik-Gehäuseunterteil (Wände, Boden, 4 Bossen, Lüftungsschlitze, Kabelausschnitt).
  - `T3_osch_flaschenoeffner` — OSHW-Paket (Flaschenöffner-Anhänger + README, LICENSE, BOM).
- **Output-Konvention:** `===FILE: name===` … `===END FILE===`; Code muss headless laufen und
  ein STL erzeugen; T3 zusätzlich Doku-Dateien.
- **Generierung:** Temperatur 0.2 (Default für E1–E7), max_tokens 8192; Token-/Zeitbudget geloggt.

## Experimente
- **E0 Setup & Smoke:** Installation, Versionen, verifizierte Cheatsheets, Harness-Selbsttest.
- **E1 Baseline-Matrix (Single-Shot):** 2 × 7 × 3 = 42 Runs. Primär: build_ok, spec_ok,
  functional_ok; Sekundär: Probe-Genauigkeit, Bbox-/Volumenfehler, Overhang, Druckbarkeit, Tokens, Zeit.
- **E2 Ausführungs-Feedback-Loop:** dieselben 42 Zellen, bis zu 3 Reparaturrunden mit
  deterministischem Feedback (Compilerfehler bzw. Metrik-Fehlbericht). Vergleich zu E1-Initiallauf;
  zusätzlich „Final nach Loop“ vs. „Single-Shot“.
- **E3 Cheatsheet-Ablation:** für `solidcraft`, `xyzcadrs_fuzzyometry`, `xyzcadrs` auf T1 (bzw. T2)
  ohne Cheatsheet (2 Modelle × 3 Tools × 1 Aufgabe = 6 Runs); Vergleich mit E1.
- **E4 Rollen-Pipeline vs. Single-Agent:** 2 Modelle × 2 Tools (`openscad`, `cadquery`) × 3 Aufgaben
  = 12 Runs; Rollen: Spec Engineer → CAD Engineer → Build → Printability/OSH Reviewer → max. 1 Repair.
  Vergleich mit E1/E2; Kosten (Tokens, Zeit) und Qualität.
- **E5 Reviewer-Audit:** (a) Defekt-Injektion in N Artefakte (bekannte Fehler: falsche Bbox,
  fehlendes Loch, nicht wasserdicht, Overhang) → Erkennungsrate von LLM-Reviewer vs. Validator;
  (b) Review bestehender Artefakte ohne Metrikgabe → Sensitivität/Spezifität.
- **E6 Selbstbewertungs-Kalibrierung:** Stichprobe N=16 Artefakte (E1, erfolgt/fehlgeschlagen);
  jedes Modell bewertet eigene und fremde Artefakte (anonymisiert) mit/ohne Metrikbericht;
  Vorhersage vs. Ground Truth (Accuracy, False-Positive-Rate, Overclaiming).
- **E7 Tool-Mikrobenchmark:** Referenzgeometrie (Box 20×10×5 mit Durchgangsloch d=3) in allen Tools
  von mir implementiert; 3 Builds je Tool: Zeit, Wasserfestigkeit, Dreieckszahl, Volumenfehler,
  Determinismus, Parameteränderung (Länge 20→30), LOC/Setup-Aufwand.
- **E8 Reproduzierbarkeit/Temperatur:** 3 Repeats für 4 Zellen (2 Modelle × 2 Tools, T1) bei
  T=0.2; zusätzlich T=0.8 für 4 Zellen; Varianz der Erfolgsquote und Metriken.
- **E9 Offene Aufgabe (explorativ):** „Nützliches OSH-Schreibtischteil“ (2 Modelle × 2 Tools,
  `openscad`, `cadquery` = 4 Runs) mit Rubrik (Funktion, Druckbarkeit, OSH-Paket, Originalität);
  blindes LLM-Judging mit Begründung + deterministische Metriken.
- **E10 Nachhaken (organisch/implizit):** Nur falls Zeit: Freiform-Aufgabe (z. B. ergonomischer
  Griff/Verstärkung) für `xyzcadrs_fuzzyometry` vs. `cadquery`/`openscad`; prüft Tool-Aufgaben-Fit.

## Stopp-/Abbruchregeln
- Timeout Tool-Build: 180 s (Implicit-Render bei Bedarf 300 s), Modell-Call 300 s.
- API-Fehler werden 2× wiederholt, dann als `api_error` gewertet (nicht verworfen).
- Kein manuelles Nachbessern generierten Codes; nur der Proband repariert.
- Alle Läufe bleiben im Datensatz, auch Fehlschläge/Timeouts.

## Analyse
- Hierarchische Erfolgsquote (Wilson-KI), McNemar/Exakter Test für E2/E4, gepaarte Vergleiche,
  Tool-/Modell-Effekte getrennt; qualitative Fehlerklassifikation (Parse, API, Geometrie, Mesh,
  Dimension, Printability, OSH-Doku).
- Keine Kausalbehauptung aus unbeobachteten Konfundierungen; Limitationen in der Publikation.
