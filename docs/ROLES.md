# Rollen und Agenten

Rollen sind getrennte Prompt-Verträge mit definierten Ein-/Ausgaben. In E1/E2 ist nur `cad_engineer`
aktiv (Single-Agent). E4 schaltet die Pipeline `spec_engineer → cad_engineer → build_verifier →
printability_reviewer → (repair) → osh_auditor` frei. `build_verifier` ist deterministischer Code,
kein LLM. `judge` und `literature_verifier` arbeiten blind bzw. API-gestützt.

| ID | Rolle | Prompt-Datei | Eingabe | Ausgabe | LLM? |
|---|---|---|---|---|---|
| R0 | Versuchsleiter | — (ich) | Protokoll, Daten | Entscheidungen, Doku | nein |
| R1 | Spec Engineer | `agents/roles/spec_engineer.md` | Task-Brief | Engineering-Checkliste + Plan (JSON/MD) | ja |
| R2 | CAD Engineer / Proband | `agents/roles/cad_engineer.md` | Spec, Tool-Cheatsheet | Code im Sentinel-Format | ja |
| R3 | Build Verifier | `experiments/harness.py` | Code | Exitcode, Logs, STL | nein |
| R4 | Printability Reviewer | `agents/roles/printability_reviewer.md` | Spec, Code, Metriken (optional) | JSON-Verdikt + Mängelliste | ja |
| R5 | OSH Auditor | `agents/roles/osh_auditor.md` | T3-Paketdateien | JSON-Rubrik + Begründung | ja |
| R6 | Adversarial Critic | `agents/roles/adversarial_critic.md` | Protokoll/Ergebnisse | Konfundierungen, Gegenargumente | ja |
| R7 | Literature Verifier | `experiments/verify_refs.py` (+ ggf. LLM) | Suchtreffer | API-geprüfte Metadaten | teils |
| R8 | Judge | `agents/roles/judge.md` | Artefakte ohne Modell-ID | Rubrik-Scores + Begründung | ja |
| R9 | Repair Engineer | `agents/roles/repair_engineer.md` | Fehler-/Metrikfeedback | korrigierter Code | ja |

## Handoff-Regeln (E4)
1. R1 erhält nur den Task-Brief + Toolname, erzeugt eine prüfbare Checkliste (keine Lösung nötig).
2. R2 erhält Checkliste + Spec + Cheatsheet, liefert Dateien im Sentinel-Format.
3. R3 baut und validiert; das Ergebnis ist die einzige Erfolgsinstanz.
4. R4 erhält Spec, Code und (Arm A) Metrikbericht bzw. (Arm B) nur Code; liefert JSON
   `{verdict: pass|fail, issues: [...], fix_instructions: "..."}`.
5. Bei `fail` und Budget: R9 repariert einmal mit R4-Begründung + Buildergebnis.
6. R5 prüft bei T3 das OSHW-Paket gegen die 8-Punkte-Rubrik; R8 bewertet offene Aufgabe E9 blind.

## Wichtig
- Rollen sind keine Persönlichkeiten, sondern Verantwortlichkeiten mit Artefaktgrenzen.
- Kein Rollen-Prompt darf Validator-Ergebnisse erfinden; Unklarheit = `fail`/`unknown`.
- Alle Rollen antworten in der geforderten Sprache (Deutsch oder Englisch) und liefern parsebares
  JSON, wo das Schema es verlangt.
