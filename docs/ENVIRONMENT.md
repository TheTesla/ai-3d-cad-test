# Environment and Provenance (Stand 2026-12-21)

**[EIGENE ERKENNTNIS]** Deterministische Aufnahme der Laufzeitumgebung für die Reproduktion der
Experimente. Alle Angaben mit `--version` bzw. `importlib.metadata` aus der Projekt-venv erhoben;
Commits und Rohdaten sind im Git-Repository (`git@github.com:TheTesla/ai-3d-cad-test.git`)
versioniert.

## Host
- Linux 7.0.0-43-generic x86_64, Shared GPU Pool (Login-Shell: 4 Kerne, 8 GB Limit; schwere
  CPU-Jobs laufen über `gpu run --wait -g 0 -t …`, dort 2 Kerne/4 GB).
- Arbeitsverzeichnis: `~/ai-cad-lab` (8,0 GB inkl. `.venv`, Build-Verzeichnisse, STLs).
- Python: 3.12.3 in `.venv` (Projekt-venv, mit `uv` verwaltet).

## Python-Pakete (`.venv`)
| Paket | Version |
|---|---|
| numpy | 2.5.5 |
| scipy | 1.18.1 |
| trimesh | 5.2.5 |
| shapely | 2.2.0 (für N1 nachinstalliert: `uv pip install --python .venv/bin/python shapely`) |
| pillow | 13.0.0 |
| numba | 0.68.1 |
| cadquery | 2.8.0 |
| build123d | 0.15.0 |
| solidcraft | 0.68.0 |
| xyzcadrs | 0.4.1 |
| fuzzyometry | 0.0.11 |
| rtree | 1.4.1 |
| networkx | 3.7 |

## CAD-Tools
| Tool | Version / Aufruf |
|---|---|
| OpenSCAD | 2021.01 (`tools/squashfs-root/AppRun -o out.stl part.scad`) |
| CadQuery | 2.8.0 (`.venv/bin/python part.py`) |
| build123d | 0.15.0 (`.venv/bin/python part.py`) |
| FreeCAD | 1.1.3 Rev. 20260725 (`QT_QPA_PLATFORM=offscreen tools/conda-cad/bin/freecadcmd part.py`) |
| SolidCraft | 0.68.0 (`.venv/bin/python part.py`, headless Engine) |
| xyzcadrs | 0.4.1 (`.venv/bin/python part.py`, Auflösung 0.4–0.5 mm) |
| xyzcadrs+fuzzyometry | xyzcadrs 0.4.1 + fuzzyometry 0.0.11 (identisches Feld) |

## LLM-Endpunkt (Hauptexperimente E1–E4, E8, E9, E12)
- `http://127.0.0.1:4000/v1` (OpenAI-kompatibel, beliebiger Key; kein GPU-Zugriff nötig).
- Modelle: `glm-5.3-flash`, `deepseek-v4.1-flash-1214`; Generierung T=0,2, max_tokens 32768
  (E9 OpenSCAD 65536), Seeds s. `docs/EXPERIMENT_PLAN.md` und Rohdaten in
  `experiments/results/`.

## Reproduktion (Kurzfassung)
```bash
cd ~/ai-cad-lab
source .venv/bin/activate
python experiments/harness.py --smoke                     # Tool-Smoke-Tests
gpu run --wait -g 0 -t 20m .venv/bin/python experiments/ambitious_benchmark3.py
gpu run --wait -g 0 -t 15m .venv/bin/python experiments/ambitious_benchmark4.py
gpu run --wait -g 0 -t 15m .venv/bin/python experiments/ambitious_benchmark5.py
.venv/bin/python experiments/analyze_ambitious.py
xvfb-run -a .venv/bin/python experiments/render_ambitious_figure.py D4_getriebe
.venv/bin/python experiments/analyze_slice.py             # N1-Auswertung (slice_analysis.py vorher)
.venv/bin/python scripts/build_html.py
.venv/bin/python experiments/verify_publication.py
```

Commit-Stand dieses Dokuments: `0748b94977f4b8db44f5b338634ad3b75b188ed4` (main, 2026-12-21).

## Hinweise
- Die Validierung ist rein deterministisch (trimesh/shapely/Probes, 100-Punkte-Rubrik in
  `docs/AMBITIOUS_PARTS.md` und `docs/COMPLEX_BENCHMARK.md`).
- STLs und Build-Verzeichnisse unter `experiments/*_runs/` sind gitignoriert; Rohdaten-JSONs,
  Code-Generatoren, Figuren und Dokumente sind versioniert.
- Shapely ist die einzige nachträglich ergänzte Abhängigkeit (N1); ohne es schlägt nur
  `slice_analysis.py` fehl, alle übrigen Experimente sind unabhängig davon.
