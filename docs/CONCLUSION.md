# Conclusion

**[EIGENE ERKENNTNIS]** Ein starkes Reasoning-Modell (DeepSeek-V4.1-Flash) erzeugte in unserer
Studie mit 20/21 bestandenen Zellen zuverlässig maßhaltige, wasserdichte und nach unseren
FDM-Metriken druckbare CAD-Modelle aus präzisen Spezifikationen – über sieben sehr
unterschiedliche headless Tools (OpenSCAD, CadQuery, build123d, FreeCAD, SolidCraft, xyzcadrs,
xyzcadrs+fuzzyometry). Das schnellere Modell GLM-5.3-Flash erreichte 10/21; seine Fehler waren
fast ausschließlich semantisch-geometrisch (Rotation, Zentrierung, Top-Face-Booleans, unendliche
Zylinder, API-Halluzinationen) und wurden von deterministischen Probes gefunden, nicht von
Compilern. Die Effektgröße hängt von der Auswertungsregel ab (strenger Erstlauf 14/21 vs. 10/21;
mit Token-Rescue und korrigiertem Cheatsheet 20/21 vs. 10/21); die Richtung bleibt stabil.

**[EIGENE ERKENNTNIS]** Die Tool-Wahl ist zweitrangig gegenüber Modellfähigkeit und
Dokumentationsqualität. Mit verifizierten Cheatsheets sind CSG-, B-Rep- und implizite Tools
nutzbar; ohne Cheatsheet fielen SolidCraft, xyzcadrs und fuzzyometry auf 0/6. Ein eigener
Semantikfehler im fuzzyometry-Cheatsheet (`max` statt `min` für Union) wirkte wie ein Modellfehler
und belegt, dass Dokumentation semantisch per Referenz-Probes getestet werden muss. Alle Tools
liefern im Mikrobenchmark wasserdichte, deterministische Meshes; implizite Verfahren haben
auflösungsbedingt ~1,4 % Volumenfehler, Legacy-xyzcad ist ~22× langsamer als xyzcadrs und
erreichte 724 MB Peak-RSS.

**[EIGENE ERKENNTNIS]** Prozessseitig hilft ein deterministischer Reparatur-Loop mit Compiler- und
Probe-Feedback (30/42→35/42, p=0,0625, also Richtungshinweis ohne Signifikanz auf α=0,05; 5
Build-Regressionen, 7 erfolglose Zellen). Eine Rollen-Pipeline aus Spec Engineer, CAD Engineer,
Reviewer und OSH Auditor brachte im selben Zellset keinen Qualitätsgewinn gegenüber Single-Shot
(10/12) und schnitt schlechter ab als der deutlich billigere Reparatur-Loop (E2 11/12), bei
Median 14 391 vs. 3 835 Tokens. LLM-Reviews erkannten code-sichtbare Defekte, produzierten ohne
Metriken aber False Positives auf sauberen Referenzen; Selbstbewertungen waren ohne Evidenz
überschätzt. Metriken halfen DeepSeek (4/6→6/6), nicht GLM (5/6→4/6 trotz steigender Konfidenz).
Blinde LLM-Judges urteilten bei GLM-Entwürfen modellabhängig divergierend und sind kein Ersatz
für deterministische Metriken.

**[EIGENE ERKENNTNIS]** OSHW-Pakete waren mit expliziter Checkliste vollständig (T3: 14/14 mit
8/8; E9: 4/4 mit 8/8), aber der Doku-Score ist geometrie-blind: In E9 waren nur 2/4 Pakete
tatsächlich druckbar. OSHW-Qualität braucht daher ein kombiniertes Kriterium aus Geometrie-/
Druckbarkeitsprüfung, Doku-Compliance, Lizenz und menschlicher Endprüfung (Slicer, physischer
Druck, Rechtsprüfung).

**[EIGENE ERKENNTNIS]** Der von uns entwickelte OOM-Prozess (Prozessgruppen-Watchdog, RSS-Cap
3200 MB, `oom_score_adj=800`, Thread-Caps, Batch-Limits, Checkpoints/Resume) verhinderte
Speicherkollaterale; maximal beobachtet wurden 468 MB RSS, der Guard-Fehlertest tötete einen
Hog bei 209 MB gegen 150 MB Cap. Reasoning-Modelle brauchen explizite Token-Budgets: 5/21
DeepSeek-Zellen wurden bei 8192 Tokens im Reasoning abgeschnitten und bestanden nach Erhöhung
auf 32768 alle; im offenen Brief reichten 32768 nicht, 65536 bestand (50 684 Completion-Tokens,
47 716 Reasoning).

**[EIGENE ERKENNTNIS] Komplexere Werkstücke (E11, E12):** In einem deterministischen
Referenzbenchmark mit drei komplexeren Werkstücken (Lagerbock, Gehäuse mit Kühlrippen, organischer
Griff) über alle sieben Tools bestehen zwar alle 21 Kombinationen die Spezifikation, aber die
Tool-Stärken unterscheiden sich klar nach Disziplin: FreeCAD gewinnt Mechanik (98,6 P.) und
Elektronik (97,2 P.), xyzcadrs die Organik (88,9 P.); xyzcadrs+fuzzyometry liefert die glätteste
Oberfläche (0,7 % Kanten >45°) bei +3,3 % Volumen; OpenSCAD ist in Mechanik/Elektronik stark,
in der Organik wegen teurer Kugel-CSGs aber mit 66,8 s das langsamste Tool. Auf dem komplexen
D1-Lagerbock besteht GLM in E12 überraschend 7/7 Zellen, DeepSeek 6/7 (einziger Fehler:
OpenSCAD-Doppelkörper deckt Bohrungen zu, +23,1 % Volumen) – Modellunterschiede sind aufgaben-
und spezifikationsabhängig, nicht generell.

**[EIGENE ERKENNTNIS] Weitere anspruchsvolle Bauteile (E16):** Auch Kreiselpumpe-Laufrad,
Faltenfilter und Kettenrad wurden in allen sieben Tools identisch gebaut und bestanden
Basis/Variante; FreeCAD gewinnt Pumpe (96,6) und Kettenrad (93,5), OpenSCAD den Faltenfilter
(92,5) und das Stirnzahnrad (90,8); alle Tools sind korrekt, Unterschiede liegen in Effizienz,
RAM, LOC und Parametrik (docs/TOOL_SELECTION_MATRIX.md).

**[EIGENE ERKENNTNIS] Gleichungsgetriebene Modellierung, Verrundungen und Fasen (E16 D8–D12):**
Wärmetauscher, Flanschkupplung, Stehlager, Evolventenzahnrad und verrundete Klemmplatte bestehen
in allen sieben Tools (35/35 Kombinationen). FreeCAD gewinnt vier der fünf Bauteile (95,8–97,8),
das Evolventenzahnrad mit 89,3 vor dem nativen SolidCraft-Zahnrad (88,1). Werden die Tools mit
ihrer eigentlichen Gleichungs-/Kurvenfähigkeit genutzt (BSplines, gear.insert, implizites
inv()-Feld, native fillet/chamfer-Operationen), bleiben Fehler klein (≤0,06 % Volumen) und
Laufzeiten kurz; Hilfskonstruktionen wie eine periodische Spline durch 270 Punkte oder OpenSCADs
hull() aus 8 Kugeln sind um Größenordnungen teurer (OOM bzw. 15 s).

**[EIGENE ERKENNTNIS] Schichtweise Druckbarkeit (N1):** Die virtuelle Slicer-Analyse trennt
stützenfreie Teile (D4, D5, D7, D11), reine Brückenteile (D6, D10) und echte Überhangfälle
(D8 obere Rohrplatte ~2 518 mm², D9 oberer Flansch ~1 455 mm²). `spec_ok` und der bisherige
Proxy hätten das nicht gezeigt; für die OSHW-Paketierung heißt das: Stütz-/Orientierungsangabe
oder Geometrieanpassung mitliefern.

**[EIGENE ERKENNTNIS] Echte Baugruppen (E17):** Schraubstock, Schraubzwinge, zweistufiges
Schräggetriebe, 2-Gang-Schaltgetriebe und Keilriemen-CVT wurden als komplette Mehrtteil-Baugruppen
mit Kinematik, Boolescher Interferenzprüfung und OSHW-Paketen umgesetzt. Der entscheidende Schritt
über einzelne Werkstücke hinaus ist eine Assembly-Ebene (Platzierung, Zustände, Kinematik,
Interferenz), die die einzelnen CAD-Kernel nicht einheitlich mitbringen: FreeCAD/CadQuery/
build123d/SolidCraft unterstützen Mehrteil-Dokumente, OpenSCAD nur STL-Import, xyzcadrs gar nicht.

**[EIGENE ERKENNTNIS]** Der optimale Prozess ist eine verifikationsgetriebene Schleife:
präzise, koordinatenbasierte Spezifikation mit Akzeptanz-Probes → semantisch getestetes,
versioniertes Cheatsheet → Code-Generierung mit ausreichendem Token-Budget → deterministischer
Build-/Mesh-/Probe-Validator → maximal 3 gezielte Reparaturen → OSHW-Checkliste → Slicer- und
physischer Drucktest sowie menschliche Endprüfung. Rollen sind nützlich für Struktur und
Compliance, nicht als Ersatz für Verifikation. Größte offene Fragen: physische Druckvalidierung,
Organik-/Baugruppen-Aufgaben, größere Stichproben und formale Spezifikations-/Metrologieverfahren.

**[EIGENE ERKENNTNIS] Parametrische Baugruppen (E19):** Alle fünf Baugruppen lassen sich aus
einer Parameterquelle regenerieren; fünf alternative Auslegungen (XL-Schraubstock, 25-mm-
Zwingenraster, neues Schaltgetriebe 17/35·19/33·25/27, CVT mit a=200 mm, Getriebe β=10°)
validieren mit 0 Interferenzen. Die Parametrisierung deckte drei latente Fehler auf
(Spindelspitze, Überdeckung, Phasenkriterium) und senkte die Zahlenliteral-Duplikation um
41 %; der radon-MI sinkt durch die Quelltextgeneratoren (Metrik-Artefakt), alle Module bleiben
Grade A.

**[EIGENE ERKENNTNIS] Kompletter Schraubstock in allen 7 Tools (E20):** Erstmals wurde eine
komplette E17-Baugruppe (13 Teile, voller Detailgrad) in allen sieben Tools gebaut — 91/91
Teileläufe spezifikationskonform; die montierte Baugruppe besteht die exakte
Interferenzprüfung in 5/7 Tools mit 0 Fehlern. xyzcadrs(+fuzzyometry) scheitern nur an der
0,15-mm-Spalte Mutter/Muttertasche (0,39 mm³ Restschnitt bei impliziter Auflösung 0,35/0,15 mm).
FreeCAD bleibt mit 98,7 P. und 3,7 s für 13 Teile das effizienteste Tool.
