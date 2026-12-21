# AI-CAD Research Lab — README

Experimentelle Untersuchung: Wie erstellen KI-Modelle optimal 3D-Konstruktionen für 3D-Druck und
Open Source Hardware (OSHW)? Vergleich zweier lokaler Modelle (GLM-5.3-Flash, DeepSeek-V4.1-Flash)
über mehrere headless CAD-Tools und Aufgabenbereiche.

## Struktur
- `AGENTS.md` — eingefrorene Projektregeln (einmal geschrieben, nur Verweise)
- `docs/` — Strategie, Kritik/Gegenvorschläge, Versuchsplan, Rollen, Metriken, Hypothesen, Ergebnisse, Literatur
- `agents/roles/` — Rollen-Prompts (Spec Engineer, CAD Engineer, Reviewer, OSH Auditor, Critic, Judge)
- `experiments/` — Harness, Tasks, Rohdaten (`results/`), generierter Code, STLs
- `tools/` — Tool-Setup, Cheatsheets (verifizierte Minimalbeispiele), Wrapper
- `literature/` — verifizierte Quellen (`references.json`, Notizen)
- `publication/` — finales Paper (`PUBLICATION.md`, `PUBLICATION.html`), Nature-Stil-Manuskript (`NATURE_PAPER.md`/`.html`) und Vergleichsbilder (`figures/`)
- `docs/VISUAL_ANALYSIS.md` — visuelle Auswertung der STL-Ergebnisse mit Bewertung
- `docs/COMPLEX_BENCHMARK.md` — E11: komplexe Werkstücke, Punkte je CAD-Tool und Disziplin
- `docs/COMPLEX_LLM.md` — E12: LLMs auf komplexen Werkstücken (D1/D3, alle 7 Tools)
- `docs/AMBITIOUS_PARTS.md` — E16: anspruchsvolle Ingenieurbauteile (D4 Stufenzahnrad, D5 Kreiselpumpe, D6 Faltenfilter, D7 Kettenrad, D8 Wärmetauscher, D9 Flanschkupplung, D10 Lagerbock, D11 Evolventenzahnrad, D12 Klemmplatte mit Fasen) in allen 7 Tools
- `publication/figures/fig_e16_*.png` — 2×7-Matrizen (Basis + Variante) der E16-Bauteile D4–D12 (u. a. D11 Evolventenzahnrad aus der Evolventengleichung, D12 Klemmplatte mit Verrundungen/Fasen)
- `docs/SCORING_SENSITIVITY.md`, `docs/E1_SENSITIVITY.md` — Sensitivitätsanalysen
- `docs/SLICER_VALIDATION.md` — N1: schichtweise Druckbarkeitsanalyse (virtueller Slicer) der E16-STLs
- `docs/TOOL_SELECTION_MATRIX.md` — welche CAD-Software ist für welche Aufgabe optimal
- `docs/DIALOG.md` — bereinigtes Dialogprotokoll (ohne Code/Tool-Logs)
- `docs/ASSEMBLY_*.md` — E17: fünf Mehrtteil-Baugruppen (Schraubstock, Schraubzwinge, Getriebe fest/schrägverzahnt, Schaltgetriebe, CVT) + Werkzeugvergleich (`docs/ASSEMBLY_TOOLS.md`)
- `hardware/` — OSHW-Pakete der fünf Baugruppen (BOM.csv, Aufbauanleitung, Lizenz, Quellenverweis)
- `docs/E18_E17_TOOL_MATRIX.md` — E18: E17-Komponenten im 7-Tool-Vergleich (Erfolgsmatrix, Punkte, Befunde)
- `docs/E19_PARAM_VARIANTS.md` — E19: fünf parametrische Varianten der Baugruppen (Ein-Quelle-Parameter verifiziert)
- `docs/E20_VISE_ALL_TOOLS.md` — E20: kompletter Schraubstock (13 Teile) in allen 7 Tools, mit Baugruppen-Interferenzprüfung
- `docs/MAINTAINABILITY.md`, `docs/MAINTAINABILITY_NOTES.md` — Wartbarkeitsmetriken (radon/AST, Baseline vs. final)
- `logs/GOAL_LOG.md` — Ziel-Checkpoints via `scripts/goal "Phase" "Reflexion"`
- `artifacts/` — Smoke-Tests und Zwischenprodukte

## Quick start
```bash
cd ~/ai-cad-lab
source .venv/bin/activate
python experiments/harness.py --smoke            # Tool-Smoke-Tests
python experiments/run_experiment.py --exp E1    # Baseline-Matrix
python experiments/analyze.py                    # Kennzahlen/Tabellen
xvfb-run -a .venv/bin/python experiments/render_figures.py  # Vergleichsbilder (STL + Bewertung)
.venv/bin/python experiments/complex_benchmark.py # E11: 3 Werkstücke x 7 Tools (Session: gpu run -g 0)
.venv/bin/python experiments/analyze_complex.py    # E11-Punkte/Tabellen
xvfb-run -a .venv/bin/python experiments/render_complex_figures.py  # E11-Bilder
.venv/bin/python experiments/run_complex_llm.py --stage generate  # E12 Modellaufrufe
.venv/bin/python experiments/analyze_complex_llm.py                # E12-Tabellen
xvfb-run -a .venv/bin/python experiments/render_e12_figure.py      # E12-Bild
.venv/bin/python experiments/ambitious_benchmark.py  # E16 D4/D7 (Session: gpu run -g 0)
.venv/bin/python experiments/ambitious_benchmark2.py # E16 D5/D6
.venv/bin/python experiments/ambitious_benchmark3.py # E16 D8–D10 (Wärmetauscher, Kupplung, Lagerbock)
.venv/bin/python experiments/ambitious_benchmark4.py # E16 D11 Evolventenzahnrad (Evolventengleichung, tool-idiomatisch)
.venv/bin/python experiments/ambitious_benchmark5.py # E16 D12 Klemmplatte mit Verrundungen und Fasen
.venv/bin/python experiments/analyze_ambitious.py
xvfb-run -a .venv/bin/python experiments/render_ambitious_figure.py D4_getriebe
.venv/bin/python experiments/asm_vise.py all         # E17-A1 Schraubstock (build/validate/export)
.venv/bin/python experiments/asm_clamp.py all        # E17-A2 Schraubzwinge
.venv/bin/python experiments/asm_gearbox.py all      # E17-A3 Schrägzahnradgetriebe (i=5,093)
.venv/bin/python experiments/asm_shift.py all        # E17-A4 Schaltgetriebe 2 Gänge + Leerlauf
.venv/bin/python experiments/asm_cvt.py all          # E17-A5 Keilriemen-CVT
.venv/bin/python experiments/e17_tool_assembly.py    # E17 Werkzeugvergleich Baugruppen
.venv/bin/python experiments/e18_e17_tool_matrix.py  # E18 E17-Komponenten in 7 Tools (Session: gpu run -g 0)
.venv/bin/python experiments/analyze_e18_matrix.py   # E18 Auswertung -> docs/E18_E17_TOOL_MATRIX.md
.venv/bin/python experiments/e19_param_variants.py  # E19 parametrische Varianten (Session: gpu run -g 0)
.venv/bin/python experiments/e20_vise_all_tools.py  # E20 kompletter Schraubstock in 7 Tools (Session: gpu run -g 0)
.venv/bin/python experiments/e20_vise_all_tools.py assembly  # E20 Baugruppenprüfung je Tool (Session: gpu run -g 0)
.venv/bin/python experiments/analyze_e20.py        # E20 Auswertung -> docs/E20_VISE_ALL_TOOLS.md
.venv/bin/python scripts/maintainability_report.py final  # Wartbarkeitsbilanz -> docs/MAINTAINABILITY.md
.venv/bin/python experiments/make_hardware_packages.py  # OSHW-Pakete hardware/
.venv/bin/python experiments/slice_analysis.py      # N1 Schichtanalyse (Session: gpu run -g 0)
.venv/bin/python experiments/analyze_slice.py       # N1-Auswertung + fig_n1_slicer.png
.venv/bin/python scripts/build_html.py              # PUBLICATION.html + NATURE_PAPER.html
```
Modelle: `http://127.0.0.1:4000/v1` (OpenAI-kompatibel, beliebiger Key), IDs `glm-5.3-flash`,
`deepseek-v4.1-flash-1214`. Kein GPU nötig; CAD-Builds sind CPU-Jobs.

## Status (abgeschlossen)
- Strategie, Kritik/Gegenvorschläge, Rollen, Metriken, Hypothesen: `docs/STRATEGY.md`, `docs/CRITIQUE.md`, `docs/ROLES.md`, `docs/METRICS.md`, `docs/HYPOTHESES.md`
- Tools/Setup + Cheatsheets: `docs/TOOLS.md`, `tools/cheatsheets/`
- OOM-Prozess + Skill: `docs/OOM_PROCESS.md`, `experiments/oom_guard.py`, Skill `oom-safe-jobs`
- Ergebnisse: `docs/RESULTS.md` (Tabellen), `docs/FINDINGS.md` (eigene Erkenntnisse), `docs/CRITIC_REVIEW.md` (Red Team), `docs/PUBLICATION_CHECK.md`
- Literatur: `docs/LITERATURE_REVIEW.md`, `docs/BIBLIOGRAPHY.md`, `literature/references.json`, `literature/BIBLIOGRAPHY.bib`
- Publikation: `publication/PUBLICATION.md` und `publication/PUBLICATION.html`
- Conclusion: `docs/CONCLUSION.md`
- Zielreflexionen: `logs/GOAL_LOG.md` (fortlaufende Checkpoints)
