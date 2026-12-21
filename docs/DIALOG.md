# Dialogprotokoll (ohne Code / Tool-Logs)

Dieses Protokoll enthält die Nutzeranfragen und die inhaltlichen Antworten der Sitzung
vom 21.12.2026. Tool-Aufrufe, Code-Blöcke und terminal output sind ausgelassen; die
zugehörigen Artefakte und Commits stehen im Repository. Die Sitzung läuft weiter
(Arbeitsstand siehe `logs/GOAL_LOG.md` und Commit-Historie).

## 1. Veröffentlichung auf Git + .gitignore

**Nutzer:** bitte veröffentliche das projekt auf git, schreibe eine passende .gitignore

**Assistent:** Veröffentlicht unter https://github.com/TheTesla/ai-3d-cad-test
(Branch `main`, Commit bf4e77d, 1196 Dateien, ~8 MB). Die neue `.gitignore` schließt
`.venv/` (2,2 GB), `tools/conda-cad/` (4,4 GB), `tools/squashfs-root/`, `tools/*.AppImage`,
`__pycache__/`, `*.pyc`, Caches, generierte Geometrie (`*.stl` ~230 MB, `*.3mf`, `*.gcode`,
`*.obj`, `*.glb`, `*.FCStd`), `.env*` und OS-/Editor-Dateien aus. Enthalten sind Quellcode,
Docs, Publikation, Literatur, Logs und Ergebnisdaten (`experiments/results/`, Prompt-/Code-/
Antwortdateien der Runs). Remote auf SSH umgestellt; Identität lokal auf TheTesla gesetzt.
Hinweis: Repo ist public.

## 2. Bewertungskriterien kritisch hinterfragt + Vergleichsbilder

**Nutzer:** Hast Du Dir auch Kriterien zur Bewertung der Ergebnisse überlegt und kritisch
hinterfragt, angepasst, weiterentwickelt? Würdest Du Vergleichsbilder der
Konstruktionsergebnisse mit Untersuchung und Bewertung hinzufügen?

**Nutzer (Zwischenruf):** und immer zwischendurch ins git

**Assistent:** Kriterien sind in `docs/METRICS.md` definiert und wurden mehrfach kritisch
geprüft: A-priori-Kritik (`docs/CRITIQUE.md`: K2 Selbstauskunft, K5 OSHW ist mehr als ein
STL, K7 Metrikarmut, K9 Einzellauf-Fragilität; Gegenvorschläge C1–C12) und Red-Team-Kritik
(`docs/CRITIC_REVIEW.md`, Antworten in `PUBLICATION.md` §5.7: E2 nicht signifikant
p=0,0625, OSH-Score als Doku-Compliance relabelt, probe_acc als Kontinuum, E3/E5/E6/E9
explorativ, Regressionen baubar→syntax). Offen bleiben handgewählte Probes, Proxy
„printable" ohne Slicer, n=42, synthetische Aufgaben; ein Doku-Widerspruch bei der
Overhang-Schwelle (0,25 vs. tatsächlich 0,30) wurde korrigiert.

Vergleichsbilder wurden automatisch aus den echten STL-Dateien gerendert
(`experiments/render_figures.py`): `publication/figures/fig_e1_T1_rohrhalter.png`,
`fig_e1_T2_gehaeuse.png`, `fig_e1_T3_osch_flaschenoeffner.png` (2×7-Matrix, gleiche Kamera
auf Referenz-Bbox, Statusrahmen und Kennzahlen), `fig_e2_repair.png` (vorher/nachher der 5
verbesserten Zellen) und `fig_e9_open_brief.png`. Auswertung in
`docs/VISUAL_ANALYSIS.md`, eingebettet in `PUBLICATION.md`/HTML; `verify_publication.py`
fehlerfrei. Zwischencommits: d6851fc, 7114882, e8156b6, fb05d23.

## 3. Komplexere Werkstücke + Punkte je CAD-Tool und Disziplin

**Nutzer:** OK, an vielen stelle vergleichst du nur freecad mit solidcraft und vergisst die
anderen tools. Bitte baue auch einmal komplexere Werkstücke und ermittle, welche cad software
in welcher disziplin punkte, als welches tool ist für welche aufgabe am besten

**Assistent:** E11 mit drei komplexeren Referenzwerkstücken in allen sieben Tools
(OpenSCAD, CadQuery, build123d, FreeCAD, SolidCraft, xyzcadrs, xyzcadrs+fuzzyometry):
D1 Lagerbock (Mechanik), D2 Gehäuse mit Bossen/Schlitzen/Kühlrippen (Elektronik), D3
organischer Griff aus 18 Kugeln/SDF-Blends (Organik); je 2 Basis-Builds + Variante = 63
Builds, validiert mit Exitcode, Wasserfestigkeit, 1 Körper, Bbox ±1,5 mm, Volumen ±5/6 %,
14 Probes, Determinismus, Varianten-Build. Punkte-Rubrik (100): Genauigkeit 40, Zeit 15, RAM
10, Parametrik 15, LOC 10, Mesh 10. Ergebnis:

| Tool | D1 Mechanik | D2 Gehäuse | D3 Organik | Ø | Ränge |
|---|---|---|---|---|---|
| FreeCAD | 98,6 | 97,2 | 87,0 | 94,3 | 1/1/3 |
| SolidCraft | 81,3 | 86,5 | 84,7 | 84,2 | 3/3/4 |
| OpenSCAD | 85,0 | 86,7 | 77,7 | 83,1 | 2/2/7 |
| xyzcadrs | 74,7 | 81,7 | 88,9 | 81,8 | 6/5/1 |
| build123d | 78,3 | 82,3 | 82,3 | 81,0 | 4/4/5 |
| CadQuery | 77,9 | 81,1 | 78,9 | 79,3 | 5/6/6 |
| xyzcadrs+fuzzy | 72,9 | 76,5 | 87,2 | 78,9 | 7/7/2 |

Alle 21 Kombinationen bestehen spec_ok; Unterschiede liegen in Zeit, RAM, LOC, Parametrik,
Mesh und Glätte. FreeCAD gewinnt Mechanik/Elektronik, xyzcadrs Organik; glätteste Oberfläche
xyzcadrs+fuzzy (0,7 % Kanten >45°, +3,3 % Volumen). OpenSCAD ist in D3 mit 66,8 s das
langsamste Tool; build123d/CadQuery mittig, SolidCraft konsistent. FreeCADs 4 MB Peak-RSS in
D1 ist ein Messartefakt; Sieg bleibt ohne RAM-Punkte. Dateien: `docs/COMPLEX_BENCHMARK.md`,
`publication/figures/fig_e11_complex.png`, `fig_e11_scores.png`, `PUBLICATION.md` §4.11,
Empfehlung 10; Commits e95c2ae, 29c4463, ae5fe52, 57053a5.

## 4. Weiterarbeit mit goal-Befehl

**Nutzer:** bitte mit goal befhel weiter arbeiten

**Assistent:** Goal-Checkpoints 13–16 in `logs/GOAL_LOG.md` ergänzt: 13 Visuelle Auswertung
+ Kriterienkritik, 14 E11, 15 E11-Analyse/Bilder/Publikation, 16 E12. E12 ließ beide Modelle
den komplexen D1-Lagerbock in allen 7 Tools lösen (Single-Shot, T=0,2, max_tokens 32768,
Cheatsheet): GLM 7/7, DeepSeek 6/7 (Median 2170/2,4 s vs. 6483/17,3 s). Einziger Fehler:
DeepSeek/OpenSCAD erzeugt doppeltes Top-Level-`union()` plus `difference()`; das
ungeschnittene Union füllt die Bohrungen wieder zu (+23,1 % Volumen, 10/14 Probes,
`spec_volume`). Kontrast zu E1: dort GLM 10/21 vs. DeepSeek 20/21. Dokumentiert in
`docs/COMPLEX_LLM.md`, `fig_e12_llm_d1.png`, `PUBLICATION.md` §4.12, FINDINGS F13–F15,
CONCLUSION; Commits bf564bc, cc6bc08, d8c0337.

## 5. 10 Goal-Zyklen und anspruchsvolle Bauteile (laufend)

**Nutzer:** bitte 10 goal zyklen weitermachen

**Nutzer (Zwischenruf):** Bau doch mal was anspruchsvolles: Getriebe, Pumpen, Werkzeuge,
Kettenantrieb, Roboter, Fahrzeug, Filtereinsatz, Wärmetauscher

**Nutzer (Zwischenruf):** Und bitte formulierte paper auf nature niveau mit klarer
forschungsfrage, erkenntnis und conclusion

**Nutzer (Zwischenruf):** du kannst auch die gpu nutzen, bei bedarf

**Nutzer:** exportiere bitte auch unseren dialog (ohne code/toollog) ins git

**Assistent (Arbeitsstand):** E12 wurde auf D3 (organischer Griff) erweitert: GLM 5/7, DeepSeek
6/7 (gesamt über D1+D3 je 12/14). E16 wurde mit einem anspruchsvollen Getriebe-Bauteil begonnen:
D4 Stirnzahnrad (N=17, Variante N=19, Nabe, Passfeder-Nut, sechs Leichtbaulöcher) wurde identisch
in allen sieben Tools gebaut und validiert; alle sieben bestehen Basis und Variante. Punkte:
OpenSCAD 90,8, FreeCAD 89,3, xyzcadrs 88,0, xyzcadrs+fuzzy 87,9, SolidCraft 85,9, build123d 81,2,
CadQuery 81,0 (`docs/AMBITIOUS_PARTS.md`, `figures/fig_e16_d4_zahnrad.png`). Ein englischsprachiges
Nature-Stil-Manuskript mit klarer Forschungsfrage, Ergebnissen und Conclusion liegt als
`publication/NATURE_PAPER.md`/`.html` bei. Zusätzlich entstanden Sensitivitätsanalysen
(`docs/SCORING_SENSITIVITY.md`, `docs/E1_SENSITIVITY.md`). Goal-Checkpoints 17–26 dokumentieren
die Arbeitsschritte.


**Nachtrag (Goal-Zyklen 27–32):** Zusätzliche anspruchsvolle Referenzbauteile wurden in allen
sieben Tools gebaut und bebildert: D5 Kreiselpumpe-Laufrad (fig_e16_d5_pumpe.png), D6 Faltenfilter
(fig_e16_d6_filter.png), D7 Kettenrad (fig_e16_d7_kettenrad.png) sowie das bestehende D4 Zahnrad
(fig_e16_d4_zahnrad.png). Alle 7 Tools bestehen; Tool-Auswahlmatrix in docs/TOOL_SELECTION_MATRIX.md;
Markdown-Dateien (AMBITIOUS_PARTS, PUBLICATION §4.13, NATURE_PAPER, FINDINGS, CONCLUSION, README)
und HTML wurden aktualisiert.

**Nutzer (Zwischenruf):** xyzcadrs arbeitet ja mit implicit surface geometry. Hattest Du das
verstanden?

**Nutzer (Zwischenruf):** da geht natürlich deutlich mehr als im beispiel, auch freecad kann mehr,
also keine stufenzahnräder, sondern modellierung mit der entsprechenden gleichung...

**Nutzer (Zwischenruf):** es macht natürlich nur sinn, wenn man die funktionalität ausreizt und die
tools nicht schwächer nutzt, als sie tatsächlich sind

**Nutzer (Zwischenruf):** natürlich macht es auch sinn verrundungen und fasen zu bauen

**Nachtrag (Goal-Zyklen 37–46):** Drei weitere anspruchsvolle Bauteile (D8 Wärmetauscher,
D9 Flanschkupplung, D10 Lagerbock) sowie das Evolventenzahnrad D11 (echte Evolventenflanken aus
inv(α_r)=tan(α_r)−α_r, je Tool idiomatisch: BSpline in CadQuery/build123d/FreeCAD, natives
gear.insert in SolidCraft, Polygon in OpenSCAD, implizites Feld in xyzcadrs) und die verrundete
Klemmplatte D12 (fillet/chamfer-Operationen, OpenSCAD hull(), SDF) wurden in allen sieben Tools
gebaut, validiert, gescort und bebildert. Alle 49 Tool×Bauteil-Kombinationen der fünf neuen
Bauteile bestehen Basis und Variante. Wichtigste Methodenlehre: Tools nicht schwächer nutzen als
sie sind — eine naive periodische Spline durch 270 Profilpunkte kostete 1,8 GB RAM (OOM-Kill),
die idiomatische BSpline-Konstruktion nur 104 MB; OpenSCADs hull() 15 s gegenüber 0,6–1,6 s für
native Verrundungen. Dokumente (AMBITIOUS_PARTS, PUBLICATION §4.14, NATURE_PAPER, FINDINGS F18–F20,
CONCLUSION, TOOL_SELECTION_MATRIX, README) und HTML wurden aktualisiert.

**Nachtrag (Goal-Zyklen 47–52):** Ergänzend wurde eine virtuelle Slicer-/Schichtanalyse (N1)
implementiert und über alle 63 Basis-STLs der E16-Bauteile D4–D12 ausgeführt: stützenfrei
D4/D5/D7/D11, Brücken bei D6/D10, echte Überhänge bei D8 (obere Rohrplatte) und D9 (oberer
Flansch). Befund und Grenzen in docs/SLICER_VALIDATION.md und fig_n1_slicer.png; in PUBLICATION
§4.15 und NATURE_PAPER Abschnitt 8 integriert.

**Nutzer:** alles ziemlich trivial. Wo sind die echten aufbauten? Also ein ganzer Schraubstock?
Eine Schraubzwinge? Ein Getriebe mit fester übersetzung, mit schrägverzahnung, mit gangschaltung,
ein CVT?

**Nachtrag (Goal-Zyklen 57–76):** Als Antwort entstanden fünf echte Mehrtteil-Baugruppen mit
Kinematik und deterministischer Interferenzprüfung: A1 Parallel-Schraubstock (13 Teile),
A2 Schraubzwinge (8 Mechanismusteile), A3 zweistufiges schrägverzahntes Getriebe (23 Teile,
i=5,093, ε_tot 2,11/2,15), A4 Schaltgetriebe 2 Gänge + Leerlauf mit Klauenkupplung (25 Teile,
i=5,078/3,110) und A5 Keilriemen-CVT (12 Teile, i=1,604…0,670 bei konstanter Riemenlänge).
Dazu ein verifizierter Werkzeugvergleich der Assembly-Fähigkeiten der 7 Tools, fünf Figuren, fünf
Dokumentationen und OSHW-Pakete (BOM, Aufbauanleitung, CERN-OHL-S-2.0) unter hardware/.

**Nutzer:** Warum fehlt da eine Aufstellung, wie erfolgreich sie mit den Tools gebaut werden konnten?

**Nachtrag:** Nachtrag E18: Die vier repräsentativen E17-Komponenten wurden nachträglich in allen
sieben Tools nachgebaut und bewertet (docs/E18_E17_TOOL_MATRIX.md, PUBLICATION §4.17): 27/28
spezifikationskonform, 1 eingeschränkt (SolidCraft Schrägzahnrad: natives gear.insert nur als
Stirnrad um Z), 0 Fehlschläge.

**Nutzer:** weiter gehts

**Nachtrag (Goal-Zyklen 81–88):** Die fünf Baugruppen-Module wurden auf Ein-Quelle-Parameter
refaktoriert (DEFAULTS/PARAMS + ASM_<MECH>_PARAMS + constraints(); Nominalergebnisse numerisch
identisch zur Baseline). E19: fünf parametrische Varianten (Schraubstock XL, 25-mm-Zwingenraster,
neues Schaltgetriebe 17/35·19/33·25/27, CVT a=200 mm, Getriebe β=10°) neu gebaut und mit 0
Interferenzen validiert — dabei drei latente Fehler gefunden und korrigiert (Spindelspitze,
Überdeckung, ratio_ok-Vorzeichen). Wartbarkeit: Literal-Duplikation −41 %, Doc-Quote 32–100 %
(docs/MAINTAINABILITY.md, docs/E19_PARAM_VARIANTS.md).

**Nutzer:** aber schraubstock etc. wurden doch gar nicht mit unterschiedlichen tools und hohem detailgrad gebaut?

**Nachtrag E20 (Goal-Zyklen 89–92):** Berechtigte Lücke — die fünf Baugruppen existierten nur
als CadQuery-B-Rep; andere Tools nur im 2-Quader-Test (E17) und mit vier Einzelkomponenten (E18).
E20 holt das für den komplett detailgetreuen Schraubstock nach: alle 13 Teile in allen 7 Tools
(91/91 Läufe konform: wasserdicht, 1 Körper, Proben 100 %, Volumen/Bbox in Toleranz), Baugruppe
je Tool in 3 Zuständen montiert und exakt interferenzgeprüft: 5/7 PASS (0 Fehler), xyzcadrs(+fuzzy)
FAIL mit 0,39 mm³ an der 0,15-mm-Spaltstelle Mutter/Tasche (Auflösungsgrenze des Feldrenderers).
Details: docs/E20_VISE_ALL_TOOLS.md, PUBLICATION §4.19.
