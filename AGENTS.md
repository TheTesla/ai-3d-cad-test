# AGENTS.md — AI-CAD Research Lab

> FROZEN FILE. Written exactly once. Do not edit or append. All updates belong in the referenced docs.

## Mission
Investigate how AI models (GLM-5.3-Flash, DeepSeek-V4.1-Flash) can optimally produce 3D CAD
constructions for FDM 3D printing and Open Source Hardware (OSHW), and compare headless CAD tools:
OpenSCAD, CadQuery, build123d, FreeCAD (headless), SolidCraft, xyzcadrs, xyzcadrs+fuzzyometry
(plus xyzcad as legacy renderer in the micro-benchmark).

## Read order (all paths relative to this file)
1. `README.md` — project map and quick commands
2. `docs/STRATEGY.md` — experiment-leader strategy, critiques, counter-proposals
3. `docs/EXPERIMENT_PLAN.md` — hypotheses, arms, matrices, stopping rules
4. `docs/ROLES.md` + `agents/roles/*.md` — role prompts used with the models
5. `docs/METRICS.md` — deterministic validation and scoring definitions
6. `docs/TOOLS.md` — tool setup, versions, cheatsheets (`tools/cheatsheets/*.md`)
7. `docs/HYPOTHESES.md`, `docs/RESULTS.md`, `docs/FINDINGS.md` — live experiment state
8. `docs/LITERATURE_REVIEW.md`, `docs/BIBLIOGRAPHY.md`, `literature/references.json`
9. `publication/PUBLICATION.md` — final write-up
10. `logs/GOAL_LOG.md` — goal checkpoints (`scripts/goal "phase" "reflection"`)

## Non-negotiable rules
- **Ground truth is deterministic execution.** Never accept a model's claim that code builds,
  is watertight, printable, or spec-compliant without running the build and the validator.
- **Mark provenance.** Every claim in the publication is tagged `[EIGENE ERKENNTNIS]` (own
  experiment/measurement), `[RECHERCHE]` (cited external source), or `[ANNAHME]` (untested).
- **No writes to this file.** External docs are the only mutable state.
- **Reproducibility.** Every run stores prompt, raw response, generated code, stdout/stderr,
  metrics, model id, tool, task, timestamp, and seed/temperature in `experiments/`.
- **Take only needed compute.** Model calls go to `http://127.0.0.1:4000/v1` (login shell, no GPU).
  Heavy builds run in `gpu run` sessions per the `gpupool` skill; CAD jobs are CPU-only (`-g 0`).
- **OSHW deliverables.** A hardware design package needs source, license (e.g. CERN-OHL-S-2.0),
  BOM, build/print instructions, and attribution — geometry alone is not open hardware.
- **Honesty over polish.** Failed runs, broken tools, and negative results stay in the dataset.

## Fixed conventions
- Run IDs: `E<experiment>_<task>_<tool>_<model>_r<repeat>` (lowercase, no spaces).
- Task IDs: `T1_rohrhalter`, `T2_gehaeuse`, `T3_osch_flaschenoeffner`.
- Model IDs: `glm` = `glm-5.3-flash`, `deepseek` = `deepseek-v4.1-flash-1214`.
- Tool IDs: `openscad`, `cadquery`, `build123d`, `freecad`, `solidcraft`, `xyzcadrs`,
  `xyzcadrs_fuzzyometry` (legacy `xyzcad` only in micro-benchmark).
- Output parsing: model must emit files as `===FILE: name===` … `===END FILE===`.
- All experiment result tables live in `experiments/results/`; raw JSONL is append-only.
