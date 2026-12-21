# Kritische Prüfung der Vorgehensweise und Gegenvorschläge

Ausgangsvorschlag des Nutzers: Mit KI 3D-Konstruktionen für 3D-Druck und Open Source Hardware
erstellen; Versuchsreihe mit zwei Modellen (GLM, DeepSeek); KI-typische Markdown-Dateien; Agents
mit verschiedenen Rollen; Aufgaben aus verschiedenen Bereichen; CAD-Tools vergleichen (xyzcadrs
mit fuzzyometry, FreeCAD headless, CadQuery, OpenSCAD, SolidCraft, weitere); kritisch prüfen,
Gegenvorschläge testen; Daten sammeln, Thesen prüfen; Publikation mit geprüftem Literaturverzeichnis;
Strategie dokumentieren, Conclusion; Zielreflexionen; `AGENTS.md` nur einmal schreiben.

## Stärken des Ausgangsvorschlags
- Zwei Modelle erlauben Modellvergleich statt Einzelanekdote.
- Rollen und Markdown-Artefakte erzwingen Struktur und Nachvollziehbarkeit.
- Mehrere Aufgabenbereiche und viele CAD-Tools geben ökologische Validität.
- Explizite Kritik-/Gegenvorschlags-Schleife und Literaturbezug.

## Schwächen / Konfundierungen (Kritik)
K1 **Einmal-Prompt ≠ Konstruktionsprozess.** LLM-CAD-Code scheitert oft an API-Details, nicht an
   Geometrie-Verständnis. Ohne Ausführungsschleife misst man Prompt-Glück.
K2 **Erfolg wird oft nur behauptet.** Modelle erklären Code gern für „printable/watertight“;
   Selbstberichte sind keine Evidenz. Es fehlt ein unabhängiger Prüfer.
K3 **Unfaire Tool-Vergleiche.** Seltene/neue Tools (xyzcadrs, fuzzyometry, SolidCraft) sind in
   Trainingsdaten unterrepräsentiert; ohne API-Referenz misst man Bekanntheit, nicht Eignung.
K4 **Konfundierung Aufgabe × Tool × Modell.** Ohne identische Specs, identische Output-Konventionen
   und identisches Budget sind Rankings nicht interpretierbar.
K5 **„Open Source Hardware“ ist mehr als ein STL.** Lizenz, BOM, Quellen, Druckanleitung,
   Nachbaubarkeit fehlen oft; reine Geometrie erfüllt die OSHW-Definition nicht.
K6 **Rollen ohne Artefakte sind Theater.** Mehrere Rollen im selben Prompt erhöhen nur Tokens;
   Rollen müssen getrennte Ein-/Ausgaben und Prüfpflichten haben, und ihr Mehrwert muss gemessen
   werden (A/B gegen Single-Agent).
K7 **Metrikarmut.** „Kompiliert“ unterschätzt Dimensionsfehler, Wandstärke, Overhangs,
   Mehrkörper-Meshes, Materialverschwendung.
K8 **Literatur-Halluzination.** Bibliographien aus Modellwissen sind unzuverlässig; jeder Eintrag
   braucht API-Verifikation (DOI/arXiv/Crossref) und Quellenbezug im Text.
K9 **Einmaligkeit/Reproduzierbarkeit.** Ein Lauf pro Zelle ist bei stochastischer Generierung
   fragil; Temperatur/Seeds und Repeats müssen dokumentiert werden.
K10 **Unklare Abgrenzung Recherche vs. eigene Befunde.** Ohne Markierung werden Fremdergebnisse
   und eigene Messungen vermischt.

## Gegenvorschläge (alle werden getestet)
- **C1 Ausführung im Loop (E2):** Deterministischer Build-/Validierungs-Feedback-Loop (max. 3
  Reparaturen) gegen Single-Shot. Metrik: build_ok, spec_ok, functional_ok, Iterationen.
- **C2 Deterministischer Validator (alle E):** trimesh/manifold-Prüfung, Bbox, Volumen,
  Punkt-Probes (Solid/Void), Overhang, Wandstärke, Komponenten. Kein Modell-Selbsturteil.
- **C3 Cheatsheet-Grounding + Ablation (E3):** Verifizierte Minimalbeispiele pro Tool im Prompt;
  Ablation ohne Cheatsheet für unbekannte Tools. Misst Wissens- vs. Fähigkeitslücke.
- **C4 Faire Matrix (E1):** 3 Aufgaben × 8 Tool-Varianten × 2 Modelle, identische Specs/Budgets/
  Parser; standardisierte Artefakte.
- **C5 OSHW-Paket-Score (T3/E1):** Lizenz (SPDX), README-Abschnitte, BOM, Print-Settings,
  Quellen, Attribution; 8-Punkte-Rubrik.
- **C6 Rollen-Pipeline mit Artefakten (E4) + Reviewer-Audit (E5):** Spec Engineer → CAD Engineer →
  Build → Printability Reviewer → ggf. Repair; A/B gegen Single-Agent; zusätzlich Defekt-Injektion
  zur Messung von Reviewer-Sensitivität/Spezifität. Judge blind ohne Modellnamen.
- **C7 Selbstbewertungs-Kalibrierung (E6):** Modelle schätzen Build-/Spec-/Printability-Erfolg
  eigener/fremder Artefakte mit und ohne Messdaten; Vergleich mit Ground Truth (Overclaiming).
- **C8 Tool-Mikrobenchmark (E7):** Referenzimplementierungen (von mir, nicht vom Modell) für
  identische Geometrie in allen Tools: Build-Zeit, Mesh-Qualität, Parameteränderung, LOC,
  Setup-Aufwand, API-Komplexität. Trennt Tool-Eigenschaften von Modell-Fähigkeiten.
- **C9 Reproduzierbarkeit (E8):** Repeats (3×) ausgewählter Zellen, Temperaturvergleich
  (0.2 vs. 0.8, falls API es respektiert), Varianz der Erfolgsquote.
- **C10 Konventions- und Provenienzregeln:** Run-IDs, Sentinel-Dateiformat, `[EIGENE ERKENNTNIS]`
  / `[RECHERCHE]` / `[ANNAHME]` in der Publikation, `AGENTS.md` eingefroren.
- **C11 Goal-Reflexion:** `scripts/goal` als CLI-Ersatz für `/goal` (TUI-only), Checkpoints an
  jedem Meilenstein inkl. Strategieänderungen.
- **C12 Offene Aufgabe (E9, explorativ):** nicht nur exakte Spezifikation, sondern offener Brief
  („nützliches OSH-Schreibtischteil“) mit Rubrik + Deterministik, um Kreativität vs. Compliance
  zu prüfen.

## Entscheidungsregeln
Übernahme eines Gegenvorschlags nur, wenn der Testarm die Hypothese stützt oder ein klarer
Kosten-/Qualitätsvorteil belegt ist; sonst dokumentiert verwerfen und Folgeexperiment nennen.
