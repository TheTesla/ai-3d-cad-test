# Visuelle Auswertung der Konstruktionsergebnisse

**[EIGENE ERKENNTNIS]** Diese Analyse ergänzt die numerischen Tabellen in `docs/RESULTS.md` um
Vergleichsbilder der tatsächlich gebauten STL-Dateien. Alle Bilder werden automatisch mit
`experiments/render_figures.py` erzeugt:

```bash
xvfb-run -a .venv/bin/python experiments/render_figures.py
```

Die Kennzeichnung (Statusrahmen, Fehlerklasse, Probes, Bbox-/Volumenfehler, Overhang, Wanddicke,
Judge-Score) wird direkt aus `experiments/results/runs.jsonl` bzw. `e9_open_brief.json` gelesen –
es gibt keine manuelle Nachbewertung und keine nachträglich „schöngeredeten“ Zellen. Die Kamera
ist je Aufgabe auf die Referenz-Bounding-Box zentriert und für alle Zellen identisch; dadurch
sind Größen-, Lage- und Orientierungsfehler direkt sichtbar.

## Bewertungskriterien: angesetzt, kritisch geprüft, angepasst

Die Kriterien sind in `docs/METRICS.md` definiert und wurden mehrfach kritisch hinterfragt:

- **A-priori-Kritik** (`docs/CRITIQUE.md`): K2 (Selbstauskunft statt Prüfung), K5 (OSHW ist mehr
  als ein STL), K7 (Metrikarmut: „kompiliert“ genügt nicht), K9 (Einzellauf-Fragilität) führten
  zu deterministischem Validator (Bbox, Volumen, Probes, Wasserfestigkeit, Komponenten,
  Overhang, Wanddicke), OSHW-Doku-Score und Repeats/Temperaturarm.
- **Red-Team-Kritik** (`docs/CRITIC_REVIEW.md`, Antworten in `publication/PUBLICATION.md` §5.7):
  - `functional_ok` ist zu grob, um Regressionen zu zeigen → Fehlerklassen und Build-Regressionen
    werden separat berichtet (5 GLM-Zellen `baubar→syntax` unter E2).
  - Binäres `spec_ok` kippt an einzelnen Probes → `probe_acc` wird als Kontinuum berichtet
    (9/12 nicht-spec-konforme E1-Zellen haben ≥ 0,88); die Bilder bestätigen, dass mehrere
    orange Zellen geometrisch fast korrekt sind und nur an 1 Probe scheitern.
  - OSH-Score ist geometrie-blind → als **Doku-Compliance-Score** relabelt; empfohlenes
    kombiniertes Kriterium `spec_ok ∧ docs=8` (E9: 4× 8/8, aber nur 2/4 druckbar).
  - `printable` ist eine Proxy-Metrik ohne Slicer/Druck → als `[ANNAHME]` markiert, Slicer-Test
    als Folgeexperiment N1 dokumentiert.
  - Schwellen: Bbox ±1,5 mm, Volumen ±10 %, alle Probes, Overhang-Flächenanteil ≤ 30 %
    (Flächen mit Normale steiler als 45°), Wanddicke ≥ 1,0 mm, Bauraum 220×220×250 mm.
    Die frühere Angabe „≤ 0,25“ in `METRICS.md` war ein Doku-Fehler und wurde auf den
    tatsächlich im Validator verwendeten Wert 0,30 korrigiert.
- **Was offen bleibt:** handgewählte Probes statt systematischer Metrologie (N8), keine
  physischen Drucke/Slicer-Checks (N1), kleine Stichprobe (n=42), synthetische Aufgaben.

## E1 Baseline T1 — Rohrhalter (Mechanik)

![E1 T1 Rohrhalter](../publication/figures/fig_e1_T1_rohrhalter.png)

**[EIGENE ERKENNTNIS]** `functional_ok`: GLM **2/7**, DeepSeek **6/7**.
- Die Bilder machen die Fehlerart sichtbar: GLM/FreeCAD ist deutlich verschoben
  (Bbox-Fehler 9,0 mm, nur 17/22 Probes) – das ist ein grober Lagefehler, kein bloßes
  Proben-Rauschen.
- GLM/OpenSCAD, GLM/CadQuery, GLM/xyzcadrs, GLM/xyzcadrs+fuzzy sowie DeepSeek/xyzcadrs
  scheitern jeweils an 1–2 von 22 Probes (0,91–0,95) bei Bbox-Fehler 0,0 mm und Volumenfehler
  ≤ 1,6 %; im Bild sind sie kaum von den grünen Zellen zu unterscheiden. Das stützt die
  Red-Team-Kritik, dass ein Teil der `spec_ok`-Fails lokalisierte Einzelprobe-Fehler sind und
  die Binärmetrik für Grenzfälle sensibel ist.
- DeepSeek/OpenSCAD, CadQuery, build123d, FreeCAD, SolidCraft und xyzcadrs+fuzzy bestehen alle
  22 Probes und sind funktional; die Renderings zeigen konsistente Geometrie.

## E1 Baseline T2 — Elektronik-Gehäuse

![E1 T2 Gehäuse](../publication/figures/fig_e1_T2_gehaeuse.png)

**[EIGENE ERKENNTNIS]** `functional_ok`: GLM **4/7**, DeepSeek **7/7**.
- GLM/build123d zeigt ein **geschlossenes statt nach oben offenes Gehäuse** (24/33 Probes,
  Overhang 15,2 %): ein semantischer Geometriefehler, der ohne deterministische Prüfung leicht
  als „Gehäuse gebaut“ durchgehen würde.
- GLM/xyzcadrs+fuzzy: 29/33 Probes, sichtbar falsch platzierte Lüftungsschlitze/Ausschnitte
  (Deckenzentrierung/Sketch-Fehler).
- GLM/SolidCraft: kein STL (`api`-Fehler) – Platzhalter im Bild.
- Alle DeepSeek-Zellen: 33/33 Probes, Bbox 0,0 mm, Volumenfehler 7,7–7,9 % (innerhalb ±10 %),
  druckbar; die Bilder sind sich sehr ähnlich, wie bei erfüllter Spezifikation erwartet.

## E1 Baseline T3 — OSHW-Flaschenöffner

![E1 T3 OSHW-Öffner](../publication/figures/fig_e1_T3_osch_flaschenoeffner.png)

**[EIGENE ERKENNTNIS]** `functional_ok`: GLM **4/7**, DeepSeek **7/7**; **alle 14 T3-Pakete**
erreichen den deterministischen **OSHW-Doku-Score 8/8**, auch die geometrisch gescheiterten
Zellen (GLM/build123d, GLM/SolidCraft, GLM/xyzcadrs+fuzzy). Das ist der Deckeneffekt des
Doku-Scores: Dokumentation ist mit expliziter Checkliste kein Engpass, Geometrie schon.
- GLM/xyzcadrs+fuzzy: Volumenfehler 15,3 % und Bbox-Fehler 1,07 mm (Rendering weich/gerundet).
- GLM/build123d: 15/17 Probes, Volumenfehler 7,9 %.
- GLM/SolidCraft: kein STL (`syntax`).

## E2 — Reparatur-Loop: verbesserte Zellen (initial → final)

![E2 Reparatur-Loop](../publication/figures/fig_e2_repair.png)

**[EIGENE ERKENNTNIS]** 5 von 42 Zellen verbesserten sich von `functional_ok=False` auf `True`
(GLMM 4, DeepSeek 1); 30 Zellen waren schon initial funktional, 7 blieben nach bis zu 3
Reparaturrunden erfolglos. Exakter McNemar **p = 0,0625** (nicht signifikant auf α = 0,05).
Die Bilder zeigen die konkreten Korrekturen: verschobener Ring (FreeCAD T1, Bbox-Fehler),
fehlende/verschobene Bohrung (OpenSCAD T1, Probes), überflüssige Ringgeometrie
(xyzcadrs T1), falsch geschnittener Öffner (build123d T3), Syntaxfehler ohne STL
(SolidCraft T3 → final korrekt). Gleichzeitig zeigt der Datensatz 5 Build-Regressionen
`baubar→syntax` unter GLM (nicht als Bild gezeigt, aber in `runs.jsonl` und F5 dokumentiert):
der Loop kann aktiv schaden und kostet bis zu 21,7k Tokens pro erfolgloser Zelle.

## E9 — Offener Brief (explorativ)

![E9 Offener Brief](../publication/figures/fig_e9_open_brief.png)

**[EIGENE ERKENNTNIS]** n=4: Nur **2/4** Entwürfe sind druckbar (beide DeepSeek);
**4/4** erreichen OSH-Doku 8/8. GLM/OpenSCAD liefert 2 Körper und Wanddicke p5 0,96 mm
(< 1,0 mm), GLM/CadQuery baut kein STL. Die blinden LLM-Judge-Scores (Mittel über 5 Kriterien)
liegen bei GLM bei 3,00 bzw. 2,80 und bei DeepSeek bei 4,10 bzw. 4,05 – das ist mit der
objektiv schlechteren GLM-Qualität konfundiert und kein isolierter Bias-Nachweis.

## Gesamtbewertung der Bilder

**[EIGENE ERKENNTNIS]** Die visuelle Gegenprobe bestätigt die drei wichtigsten methodischen
Befunde der Publikation: (1) Die meisten Fehler sind **semantische Geometrie- und
Lagefehler**, keine Build-Fehler – sichtbar an geschlossener Gehäuseform, verschobenem Ring,
fehlenden Ausschnitten. (2) Ein Teil der `spec_ok=False`-Zellen ist bei Bbox/Volumen korrekt
und scheitert an einzelnen Probes; die Binärklassifikation darf nicht als „völlig kaputt“
gelesen werden. (3) Der OSHW-Doku-Score allein sagt nichts über Nachbaubarkeit/Druckbarkeit
(4× 8/8 bei 2/4 druckbar). Die Bilder ersetzen keinen Slicer-/Drucktest (N1) und keine
systematische Metrologie (N8), machen aber die Fehlerklassen für Menschen nachvollziehbar.
