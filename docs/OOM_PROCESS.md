# OOM-Prävention (Prozess + Guard)

Ziel: Kein OOM-Kill von Agent/Experiment, reproduzierbare Fehler statt stiller Kills.

## Regeln
1. **Nicht `free` glauben:** `free`/`nproc` zeigen den ganzen Host. Nutze `SLURM_MEM_PER_NODE`
   (Session: 17 425 MB), cgroup `memory.max` (falls endlich) oder konservativ 8 GB Login-Shell.
2. **Richtige Umgebung:** Batch-Builds in Session/Slurm-Job (`srun --jobid 3001 --overlap ...` oder
   `gpu run --wait -g 0 -t 30m ...`), nicht massiv parallel in der Login-Shell.
3. **Budget vor Start:** `available = limit - sum(RSS eigener Prozesse)`; pro Job RSS-Cap (Default
   3 200 MB, min(3 200, 45 % Limit)); Concurrency = max. 2 bei 17 GB, 1 bei 8 GB.
4. **Watchdog pro Job** (`experiments/oom_guard.py`): eigener Prozessgruppen-Start
   (`start_new_session`), RSS-Summe **aller** Prozesse der Gruppe (SolidCraft-Engine/FreeCAD-Kinder!),
   Überschreitung → `killpg(SIGKILL)`, `oom_score_adj=800` (Kernel tötet das Kind, nicht den Agent),
   Timeout ebenfalls per Gruppe, stdout/stderr in Temp-Dateien (keine Pipe-Puffer), Ausgabe auf 8 kB
   gekappt, `peak_rss_mb` geloggt.
5. **Thread-/Allocator-Kappen:** `OMP_NUM_THREADS=1`, `OPENBLAS_NUM_THREADS=1`, `MKL_NUM_THREADS=1`,
   `NUMBA_NUM_THREADS=2`, `MALLOC_ARENA_MAX=2` (setzt der Guard).
6. **Checkpointing:** jeder Lauf sofort als JSONL-Zeile; Batch mit `--resume` (überspringt
   vorhandene Run-IDs); Guard-Kills als `oom_guard` markiert, kein endloser Retry.
7. **Geometrie-Speicher begrenzen:** Implizite Felder mit Bounding-Box-Guard und Auflösung
   ≥ 0.4–0.5 mm; keine riesigen Voxelgitter; STL-Dateigröße im Blick; Validierung bei >80 MB STL
   mit weniger Strahlen.
8. **Aufräumen:** keine Idle-GPU-Sessions; Scratch in Session-`/tmp`, Ergebnisse in Home/NAS;
   `gpu session JOB` prüfen; nach Batch Prozessgruppen/Engine-Reste kontrollieren.

## Komponenten in diesem Projekt
- `experiments/oom_guard.py` — `run_guarded()`, `available_mb()`, `wait_for_memory()`, CLI.
- `experiments/harness.py` — jeder Tool-Lauf läuft über `run_guarded` (RSS-Cap aus
  `OOM_GUARD_TOOL_RSS_MB`, Default 3200).
- `experiments/run_experiment.py` — Worker-Begrenzung + Checkpoint/Resume.
- Test: `python experiments/oom_guard.py --max-rss-mb 150 -- .venv/bin/python artifacts/smoke/hog.py`
  → Kill bei ~209 MB Peak, Exitcode −9, `oom_guard_killed=true` (verifiziert).

## Warum kein `RLIMIT_AS`?
OCCT/FreeCAD/Numba/VTK reservieren großen virtuellen Adressraum (GBs) bei moderatem RSS;
`ulimit -v` führt zu falschen MemoryErrors. RSS-Watchdog + Prozessgruppe ist robust und passt zu
Slurm-/Cgroup-Grenzen.

## Verifizierte Kommandos
```bash
# Limit und aktuelle Nutzung anzeigen
srun --jobid 3001 --overlap bash -c 'echo $SLURM_MEM_PER_NODE; cat /proc/self/cgroup'
# Guard-CLI
.venv/bin/python experiments/oom_guard.py --max-rss-mb 3200 --timeout 180 -- <CMD> <ARGS>
# Batch in Session mit begrenzter Parallelität
srun --jobid 3001 --overlap env OOM_GUARD_WORKERS=2 OOM_GUARD_TOOL_RSS_MB=3200 \
  .venv/bin/python experiments/run_experiment.py --exp E1 --workers 2
```
