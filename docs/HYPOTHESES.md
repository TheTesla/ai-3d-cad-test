# Hypothesen (a priori) und Prüfdesign

| ID | Hypothese | Prüfung | Falsifikation |
|---|---|---|---|
| H1 | B-Rep/CSG-Tools (CadQuery, build123d, OpenSCAD, FreeCAD, SolidCraft) erreichen bei maßhaltigen Aufgaben häufiger `spec_ok` als implizite Tools (xyzcadrs ± fuzzyometry). | E1 Matrix, Anteil `spec_ok` je Tool-Gruppe | Implizite Tools gleich/gleich besser bei `spec_ok` |
| H2 | Deterministisches Feedback (E2) erhöht `build_ok`/`spec_ok`/`functional_ok` gegenüber Single-Shot, v. a. nach Erstfehlern. | E2 gepaart gegen E1-Initial | Kein signifikanter Zugewinn oder nur Retry-Müdigkeit |
| H3 | Cheatsheets schließen die Lücke bei unbekannten Tools (SolidCraft, fuzzyometry, xyzcadrs). | E3 ohne vs. mit Cheatsheet | Kein Unterschied → reine Fähigkeitsgrenze |
| H4 | Zwischen GLM und DeepSeek bestehen messbare Unterschiede in Erfolgsquote, Reparaturbedarf, Token/Zeit, Fehlertypen. | E1/E2/E8 | Überlappende KI, keine konsistenten Unterschiede |
| H5 | Rollen-Pipeline (E4) erhöht Qualität (bes. OSH-Score/Printability) zu höheren Kosten; LLM-Reviewer findet nur einen Teil der deterministisch erkennbaren Defekte. | E4 vs. E1/E2; E5 Defekt-Injektion | Pipeline schlechter/teurer ohne Nutzen; Reviewer erkennt alle Defekte |
| H6 | Selbstbewertungen der Modelle sind überschätzt; Metrikberichte verbessern Kalibrierung. | E6 Accuracy/FPR mit vs. ohne Metriken | Kalibriert (FPR niedrig), kein Effekt von Evidenz |
| H7 | Implizite Tools liefern wasserdichte Meshes, aber schlechtere Maßhaltigkeit/scharfe Features; fuzzyometry hilft bei glatten Übergängen, kostet API-Komplexität. | E1/E3 + E7 Mikrobenchmark | Implizite Tools maßhaltig/robust ohne Nachteil |
| H8 | Tool-Overhead unterscheidet sich stark: FreeCAD-Headless langsam/boilerplate-lastig, SolidCraft schnell zur Laufzeit aber breite API, OpenSCAD/CadQuery kompakt; Tool beeinflusst Tokens/Erfolg. | E7 + E1 Token/Zeit | Keine Unterschiede |
| H9 | Ein Lauf pro Zelle ist fragil: Wiederholungen zeigen relevante Varianz; Temperatur beeinflusst Ergebnis. | E8 (3 Repeats, T=0.2/0.8) | Varianz ~0, Temperatur ohne Effekt |
| H10 | OSHW-Pakete sind ohne explizite Checkliste unvollständig; explizite Anforderung hebt den Score. | T3 in E1 (explizit) vs. E9 offener Brief; OSH-Score | Modelle liefern ohnehin vollständige Pakete |
| H11 | Freiform-/Organik-Aufgaben begünstigen implizite SDF-Tools (Glättung, Blends), während maßhaltige Funktionsteile B-Rep begünstigen. | E10 (falls durchgeführt) | Kein Aufgaben-Tool-Interaktionseffekt |

## Entscheidungsregeln
- α = 0.05 für Bestätigungstests, aber Effektgrößen + KI immer berichten; explorative Analysen
  als solche kennzeichnen.
- Hypothesen werden nach Sicht der Daten nicht umformuliert; Abweichungen als „post hoc“ markiert.
- Negative/unklare Ergebnisse bleiben in der Publikation.
