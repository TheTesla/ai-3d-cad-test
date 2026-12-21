# Strategie des Versuchsleiters

## Rolle
Ich bin Versuchsleiter (nicht Proband): Ich lege Aufgaben, Rollen, Protokoll und Messverfahren fest,
führe die Modelle als Probanden über eine OpenAI-kompatible API, verifiziere jedes Ergebnis
deterministisch (Build + Mesh-Validierung + Spezifikations-Probes), dokumentiere Fehlschläge und
entwickle Hypothesen samt Tests. Die Modelle liefern Code und Rollen-Texte; sie sind niemals
Wahrheitsinstanz über Erfolg.

## Arbeitszyklus (7 Schritte, iterativ)
1. **Kritik** der bisherigen Vorgehensweise (Annahmen, Konfundierungen, blinde Flecken).
2. **Gegenvorschlag** als prüfbare Änderung formulieren (C1…Cn in `CRITIQUE.md`).
3. **Test** des Gegenvorschlags als kontrolliertes Experiment (E-Nummer, Metrik, Vergleichsarm).
4. **Entscheidung**: übernehmen / verwerfen / weiter prüfen — mit Daten begründet.
5. **Daten sammeln**: jede Ausführung persistent (Prompt, Antwort, Code, Logs, Metriken).
6. **Reflexion** an jedem Meilenstein via `scripts/goal` → `logs/GOAL_LOG.md`.
7. **Publikation**: Trennung `[EIGENE ERKENNTNIS]` vs. `[RECHERCHE]` vs. `[ANNAHME]`,
   verifiziertes Literaturverzeichnis (DOI/arXiv/URL per API geprüft).

## Leitprinzipien
- **Ausführbare Wahrheit statt Prosa:** Jede Behauptung über Druckbarkeit/Korrektheit wird mit
  Build-Exitcode, STL-Validierung und Probes belegt.
- **Faire Matrix:** identische Aufgabenbeschreibung, identische Output-Konventionen, gleiche
  Budgets (Tokens/Reparaturrunden/Timeout), Cheatsheet-Grounding für alle Tools (plus Ablation).
- **Blindheit wo möglich:** Reviewer/Judge sehen keine Modellnamen; Scoring nutzt deterministische
  Metriken; LLM-Judge nur für Dokumentenqualität mit Rubrik und ohne Modell-ID.
- **Negative Evidenz zählt:** Timeouts, API-Fehler, nicht druckbare Meshes bleiben im Datensatz.
- **Reproduzierbarkeit:** Pinned versions (siehe `docs/TOOLS.md`), Temperatur fixiert, Repeats für
  Varianz; Rohdaten append-only JSONL.
- resources: model calls in login shell; heavy builds in `gpu run -g 0`; no unnecessary GPU sessions.
- OOM prevention: all tool subprocesses run through `experiments/oom_guard.py` (process-group RSS
  watchdog, per-job cap 3200 MB, `oom_score_adj=800`, thread caps). See `docs/OOM_PROCESS.md` and
  skill `oom-safe-jobs`; batches run inside session 3001 with max 2 workers.

## Anpassung des „goal-Befehls“
Hermes’ `/goal` ist ein Slash-Befehl der interaktiven TUI und in dieser nicht-interaktiven
CLI-Session nicht aufrufbar. Ersatz mit gleicher Funktion: `scripts/goal "Phase" "Reflexion"`
schreibt nummerierte, zeitgestempelte Goal-Checkpoints nach `logs/GOAL_LOG.md`. Die Reflexionen
sind echte Entscheidungspunkte (Was wissen wir? Was ändert sich? Nächster Schritt?), keine Deko.
