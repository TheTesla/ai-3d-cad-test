# Literaturrecherche und Einordnung

Alle Angaben unten sind **[RECHERCHE]** und mit den verifizierten Schlüsseln aus
`docs/BIBLIOGRAPHY.md` / `literature/references.json` belegt (arXiv-API, OpenAlex-Titelabgleich,
HTTP-Abruf am 21.12.2026). Metadaten wurden nicht aus Modellwissen übernommen.

## 1. LLM und CAD-Code-Generierung
- Die Survey von Zhang et al. konstatiert schnelle Fortschritte bei LLMs und eine bislang fehlende
  umfassende Übersicht zur Integration von LLMs in CAD [zhang2025llmcadsurvey].
- Der dominante Forschungsstrang generiert **ausführbaren Code** (CSG, CadQuery, Python-CAD) statt
  tokenisierter CAD-Sequenzen: Text-to-CadQuery erzeugt CadQuery-Python, um task-spezifische
  Token-Formate und Konvertierungscode zu vermeiden [xie2025texttocadquery]; CAD-Recode übersetzt
  Punktwolken in Python-CAD-Code [rukhovich2024cadrecode]; CAD-Coder stellt ein offenes
  Vision-Language-Modell für CAD-Code-Generierung bereit [doris2025cadcoder].
- Text2CAD adressiert sequenzielle CAD-Modelle aus Text-Prompts [khan2024text2cad]; Text2CAD-Bench
  systematisiert die Evaluation text-zu-parametrischem CAD [wang2026text2cadbench]; DeepCAD liefert
  die Grundlage generativer CAD-Sequenzmodelle [wu2021deepcad].
- BlenderLLM berichtet, dass bestehende Modelle bei der Erzeugung korrekter CAD-Skripte deutliche
  Grenzen zeigen und Selbstverbesserung/Training nötig ist [du2024blenderllm].
- ReliCAD betont den Widerspruch zwischen probabilistischer LLM-Generierung und deterministischen
  CAD-Anforderungen (Zuverlässigkeit, Designintention, geometrische Validität) und fordert die
  Nutzung deterministischer CAD-Kernel-Fähigkeiten [zheng2026relicad].
- CAD-Editor adressiert textbasiertes Editieren bestehender CAD-Modelle per Locate-then-Infill
  [yuan2025cadeditor].

## 2. Werkzeugnutzung, Feedback und Reparatur
- CAD-Assistant nutzt ein VLLM als Planer mit CAD-Werkzeugen über die **FreeCAD-Python-API** und
  passt Folgeaktionen an die entstehende Geometrie an [mallis2024cadassistant]. Das stützt die
  These, dass Tool-API-Wissen und Ausführungsfeedback zentrale Erfolgsfaktoren sind.
- CADCodeVerify führt iterative Verifikation/Feedback für generierten CAD-Code ein, weil die
  Korrektheit 3D-geometrischer Anforderungen schwer direkt im Code prüfbar ist
  [alrashedy2024cadcodeverify].
- IterCAD formuliert CAD-Generierung als progressiven **Programm-Reparaturprozess** statt One-Shot
  und kritisiert explizit, dass Modelle ohne Inspektion Zwischenergebnisse frühe Fehler nicht
  korrigieren [wu2026itercad].
- EvoCAD kombiniert Sampling mit evolutionärer Optimierung über Vision-/Reasoning-Modelle
  [preintner2025evocad].
- Allgemeiner Code-Kontext: Self-Refine verbessert Ausgaben durch iteratives Selbstfeedback
  [madaan2023selfrefine]; Self-Debugging lehrt Modelle Rubber-Duck-Debugging [chen2023selfdebug].
  Unsere E2-Variante nutzt dagegen **deterministisches** Feedback (Compiler + Metriken), nicht
  Selbstfeedback.

## 3. Programmierbares CAD und Nutzbarkeit
- Gonzalez et al. untersuchen die Herausforderungen von OpenSCAD-Nutzern für 3D-Druck und zeigen,
  dass programmierbasiertes CAD trotz Abstraktionsstärke eigene Hürden hat
  [gonzalez2024openscad]; verwandte Arbeiten adressieren parametrische Definition geometrischer
  Eigenschaften [gonzalez2024parametric] und bidirektionale Programmierung in CSG-CAD
  [gonzalez2024bidirectional]. Das motiviert unsere Cheatsheet-Ablation (E3) und die
  Tool-Vergleichsstudie.

## 4. Druckbarkeit und Validierung
- Fudos et al. schlagen eine Charakterisierung der 3D-Druckbarkeit vor, die geometrische und
  fertigungsbezogene Kriterien zusammenführt [fudos2020printability]. Unsere Metriken
  (Wasserfestigkeit, Einzelkörper, Bounding-Box, Volumen, Probes, Overhang-Anteil, Wanddicke) sind
  eine pragmatische, deterministische Teilmenge solcher Kriterien; sie ersetzen keinen physischen
  Drucktest und keine vollständige Slicer-Prüfung.
- Software-Validierung: trimesh für Mesh-Laden/Prüfung [trimesh2026]; Tool-Dokumentationen für
  OpenSCAD [openscad2021], CadQuery [cadquery2026], build123d [build123d2026], FreeCAD
  [freecad2026], SolidCraft [solidcraft2026, solidcraftpythonapi2026], xyzcad [xyzcad2024],
  xyzcadrs [xyzcadrs2026], fuzzyometry [fuzzyometry2026].

## 5. Open Source Hardware
- Die OSHWA-Definition verlangt, dass Hardware-Designs öffentlich verfügbar sind, sodass jede:r
  sie studieren, ändern, vertreiben, herstellen und verkaufen kann; Dokumentation und Quellen
  gehören dazu [oshwa_definition].
- Bonvoisin et al. geben einen Überblick über Standardisierungsinitiativen im OSH-Bereich
  (Lizenzierung, IP, Dokumentationsformate, Auffindbarkeit) [bonvoisin2020standardisation].
- Die CERN Open Hardware Licence v2 ist eine etablierte Lizenzfamilie für offene Hardware
  [cern_ohl_v2]. Unsere 8-Punkte-Rubrik (Lizenz, Zweck, Druckparameter, BOM, Quelle,
  Build-Anleitung, Attribution, OSHW-Freiheiten) operationalisiert diese Anforderungen grob; sie
  ist kein Zertifizierungsersatz.

## 6. Kalibrierung und Rollen
- Verbalisierte Konfidenz von LLMs ist eine praktikable, aber nicht selbstverständlich kalibrierte
  Unsicherheitsquelle [yang2024verbalized]; Chhikara zeigt ausgeprägte Overconfidence und
  Miscalibration über neun LLMs und drei QA-Datensätze, die durch Distraktor-Prompts reduzierbar
  ist [chhikara2025confidencegap]. Das motiviert E6 (Selbstbewertung mit/ohne Messdaten).
- MetaGPT [hong2023metagpt] und ChatDev [qian2023chatdev] zeigen, dass Rollen-/Multi-Agenten-
  Pipelinessoftwareentwicklung strukturieren können; sie belegen aber nicht automatisch einen
  Qualitätsgewinn für jede Aufgabe. Deshalb testen wir Rollen als A/B-Experiment (E4) statt sie
  als Selbstverständlichkeit zu übernehmen.

## 7. Forschungslücke und Beitrag dieser Arbeit
Aus der Recherche folgt: viel Arbeit zu LLM→CAD-Code und zu iterativer Reparatur, aber wenig
**headless, deterministisch vermessene** Vergleiche über B-Rep-, CSG- und implizite CAD-Tools mit
identischen Spezifikationen und Probes; wenig Evidenz zur **Cheatsheet-/Dokumentationswirkung** bei
neuen Tools (SolidCraft, xyzcadrs/fuzzyometry); wenig zum **OSHW-Paket** als Bewertungskriterium;
und wenig zur **Kalibrierung** von Modell-Selbstaussagen in CAD. Diese Studie adressiert diese
Lücken mit 42 Baseline-Zellen, Reparatur-Loop, Ablation, Rollenpipeline, Reviewer-Audit,
Selbstbewertungs-Kalibrierung, Tool-Mikrobenchmark und Reproduzierbarkeitsmessungen.
