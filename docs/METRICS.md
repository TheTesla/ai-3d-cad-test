# Metriken und Validierung

Ground Truth = `experiments/harness.py` (Build) + `experiments/validate.py` (Mesh/Spec/Printability).
Alle Metriken werden pro Run in `experiments/results/runs.jsonl` geschrieben.

## 1. Parse & Build
- `parse_ok`: Sentinel-Dateien vollständig extrahiert, erwartete Datei vorhanden.
- `build_ok`: Tool-Prozess Exitcode 0 innerhalb Timeout und STL-Datei existiert (> 0 Bytes).
- `build_time_s`: Wandzeit des Tool-Laufs (Median bei Repeats).
- Fehlerklassen: `parse`, `syntax`, `api`, `runtime`, `timeout`, `no_output`, `api_error`.

## 2. Mesh-Qualität
- `load_ok`: trimesh lädt STL.
- `watertight`: `is_watertight` und `is_winding_consistent` (geschlossene, konsistent orientierte
  Fläche); zusätzlich `euler_number` und `degenerate_faces == 0` berichtet.
- `components`: Anzahl zusammenhängender Komponenten (Soll: 1).
- `volume_mm3`, `volume_ref_mm3`, `volume_err_rel = |V - V_ref| / V_ref`.
- `bbox_mm`, `bbox_err_mm = max_axis |dim - dim_ref|` (mm), `bbox_ok` bei ≤ 1.5 mm.
- `triangles`, `vertices`.

## 3. Spezifikations-Probes
Jede Aufgabe definiert in `experiments/tasks.json`:
- `bbox_ref_mm`: [x,y,z] Sollmaße (Toleranz 1.5 mm je Achse),
- `volume_ref_mm3`: analytische Referenz (Toleranz 10 %),
- `probes`: Liste `{p:[x,y,z], want:"solid"|"void", note}` mindestens 0.5 mm von Soll-Grenzen
  entfernt, damit Meshing-Toleranzen nicht flippen.
- `probe_acc = richtige Probes / alle Probes` (Punkt-in-Mesh via trimesh contains auf watertight Mesh).
- `spec_ok = build_ok & watertight & components==1 & bbox_ok & volume_err_rel<=0.10 & probe_acc==1.0`.

## 4. Druckbarkeit (FDM, 0.4 mm Düse, 45°-Regel)
- `overhang_frac`: Flächenanteil mit Normale `nz < -cos(45°)` und Schwerpunkt `z > zmin + 0.25 mm`
  (Boden auf Druckplatte ausgenommen). Soll ≤ 0.30 (tatsächlich in `validate.py` verwendete Grenze;
  eine frühere Fassung nannte 0.25 – korrigiert).
- `min_thickness_mm`: Voxel-EDT-Schätzung (Pitch 1.0 mm, `2·max(dist_to_outside)` bzw. 2×5 %-Quantil
  der lokalen Wanddicke; genaue Definition in `validate.py`; nur indikativ, da voxelbasiert).
  Soll ≥ 1.0 mm (typische 0.4-mm-Düse: ≥ 2 Perimeters ideal).
- `fits_volume`: Bbox ≤ 220×220×250 mm.
- `printable = watertight & components==1 & overhang_frac<=0.25 & min_thickness_mm>=1.0 & fits_volume`.
- `functional_ok = spec_ok & printable`.

## 5. OSHW-Score (nur T3, 0–8)
1. `LICENSE`-Datei vorhanden und SPDX-Kennung genannt (z. B. CERN-OHL-S-2.0).
2. README nennt Zweck und Funktionsweise.
3. README nennt Druckparameter (Material, Schichthöhe, Düse, Füllung, Orientierung).
4. BOM vorhanden (CSV/MD) mit Teilen/Mengen.
5. Quellcode (CAD) im Paket.
6. Reproduktions-/Build-Anleitung (Kommando/Tool-Version).
7. Attribution/Autor/Projektname.
8. Keine widersprüchlichen Lizenzen; OSHW-Definition (OSHW-konforme Freiheiten) adressiert.
Score = erfüllte Punkte (LLM-Auditor + deterministische Dateiprüfung).

## 6. Kosten
- `prompt_tokens`, `completion_tokens`, `model_latency_s`, `attempts`, `repair_rounds`.
- Gesamtaufwand pro erfolgreichem `functional_ok` (Tokens, Sekunden).

## 7. Aggregation
- Hierarchisch: `build_ok` → `spec_ok` → `functional_ok`; zusätzlich `osh_score` für T3.
- Wilson-95 %-Konfidenzintervalle; gepaarte Tests (McNemar exakt) für E2/E4; Bootstrap für
  Effektgrößen; Varianz aus E8.
