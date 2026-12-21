# Tools: Setup, Versionen, verifizierte Besonderheiten

Alle Tools liefen **headless** in dieser Umgebung (Login-Shell bzw. Slurm-Session 3001, 17 GB RAM).
Versionen sind aus den installierten Paketen/Binaries ausgelesen; Smokes und Referenzläufe liegen in
`artifacts/smoke/` bzw. `experiments/reference_runs/`.

| Tool | Version | Installation | Aufruf (Harness) | Besonderheiten |
|---|---|---|---|---|
| OpenSCAD | 2021.01 | AppImage entpackt nach `tools/squashfs-root/` | `tools/squashfs-root/AppRun -o out.stl part.scad` | CSG; `$fn` global setzen; `rotate([-90,0,0])` dreht Z→+Y; schnellste Builds (0.2 s Mikrobench); polygonaler Kreismesh (64 Segmente) |
| CadQuery | 2.8.0 (OCP 8.0.1.1.0) | `uv pip install cadquery` | `.venv/bin/python part.py` | Python-OCCT-B-Rep; Import ~1.6 s; `Workplane`-Normalen beachten; `Solid.makeCylinder(pnt, dir)` für freie Achsen; `exporters.export` |
| build123d | 0.15.0 | `uv pip install build123d` | `.venv/bin/python part.py` | Python-OCCT; Builder-API; `.translate()` auf einem in `Mode.SUBTRACT` erzeugten Objekt wirkt nicht wie erwartet (Fehlerquelle in E1); `align=` beachten |
| FreeCAD | 1.1.3 | conda-forge env `tools/conda-cad` (`mamba create -p ... freecad=1.1.3`) | `tools/conda-cad/bin/freecadcmd part.py` (`QT_QPA_PLATFORM=offscreen`) | `Part.makeBox`-Ecke am Vektor (nicht zentriert); `rotate(axis, angle)` Vorzeichen (Z→−Y bei +90° um X); `exportStl`; Start 0.2 s |
| SolidCraft | 0.68.0 | `uv pip install solidcraft` (lädt beim 1. Start 160 MB CLI nach `~/.cache/solidcraft`) | `.venv/bin/python part.py` | Rust-Kernel, Python-Client über MCP; `d.cmd.solid.*` (nicht `d.combine`); `d.call("file.export", path=..., format="stl")`; ~898 Kommandos, große API-Oberfläche; Laufzeit 0.2 s im Mikrobench |
| xyzcadrs | 0.4.1 | `uv pip install xyzcadrs` | `.venv/bin/python part.py` | implizites Feld `f(p)->0/1`, numba `@njit`; Rust-Marching-Cubes; `render_and_save(f, "out.stl", res)`; Bounding-Box-Guard nötig; res 0.5 mm → ~1.4 % Volumenfehler, wasserdicht |
| xyzcadrs + fuzzyometry | fuzzyometry 0.0.11 | `uv pip install fuzzyometry` | `.venv/bin/python part.py` | SDF negativ innen; `fz_and_chamfer` = AND/Subtraktion, `fz_or_chamfer` = OR/Vereinigung, `r>0` zwingend; exakte Booleans: `min`=Union, `max`=Intersection, `max(body,-hole)`=Subtraktion; `fz_cuboid` erwartet Volldimensionen |
| xyzcad (Legacy) | 0.7.3 | `uv pip install xyzcad` | nur Mikrobenchmark | gleiche Feldkonvention, Python-Renderer; im Mikrobench 18.1 s vs. 0.8 s für xyzcadrs (~22× langsamer) |
| trimesh | 5.2.5 (+ rtree 1.4.1, embreex 4.4.0) | `uv pip install trimesh rtree embreex` | Validator | ohne `rtree`/`embreex` schlagen `contains`/Ray-Casts fehl; `mesh.area_faces` ist read-only (Kopie nötig) |

## Harness-Details
- Jeder Tool-Lauf startet in eigenem Prozessgruppen-Watchdog (`experiments/oom_guard.py`):
  RSS-Cap 3200 MB, `oom_score_adj=800`, Timeout 180–300 s, Thread-Caps.
- Generierter Code muss `out.stl` im Arbeitsverzeichnis erzeugen; Sentinel-Dateiformat.
- Validierung: `experiments/validate.py` (trimesh Wasserfestigkeit/Winding/Komponenten/Volumen/Bbox;
  Punkt-in-Mesh-Probes; Overhang-Anteil; Wanddicke via Ray-Cast-p5; OSHW-Datei-Precheck).
- Referenzimplementierungen (von mir, nicht vom Modell) in `experiments/reference/` bestehen alle
  Probes und dienen der Task-/Cheatsheet-Validierung.

## Setup-Fallen (dokumentiert)
- `mamba install openscad` scheitert (kein conda-forge-Paket für linux-64); OpenSCAD-AppImage
  entpacken (`--appimage-extract`) funktioniert ohne FUSE.
- FreeCAD 1.1.3 ist in conda-forge verfügbar; `freecadcmd` braucht `QT_QPA_PLATFORM=offscreen`.
- `fuzzyometry` exportiert in `__init__.py` nichts; Import über `bodies`, `combinations`, `threads`, `gears`.
- SolidCraft-Python-Client erwartet `d.call("file.export", ...)`, nicht `d.export(...)`.
