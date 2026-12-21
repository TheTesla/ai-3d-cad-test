"""Analyze N1 virtual-slicer results -> docs/SLICER_VALIDATION.md + fig_n1_slicer.png."""
from __future__ import annotations
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "experiments"))
import render_figures as rf
import slice_analysis as sa
import ambitious_benchmark as ab

RES = os.path.join(ROOT, "experiments", "results", "n1_slice.json")
TOOLS = ab.cb.TOOLS
TOOL_SHORT = ab.cb.TOOL_SHORT
PARTS = sa.PARTS
ORDER = ["D4_getriebe", "D5_pumpe", "D6_filter", "D7_kettenrad", "D8_waermetauscher",
         "D9_flanschkupplung", "D10_lagerbock", "D11_evolventenzahnrad", "D12_klemmplatte"]
SHORT = {p: PARTS[p]["short"] for p in ORDER}


def layer_profile(stl):
    """Return zs, area[], overhang_area[] per layer for a plot."""
    mesh = sa.trimesh.load(stl, force="mesh", process=True)
    zmin, zmax = float(mesh.bounds[0][2]), float(mesh.bounds[1][2])
    xmin, ymin = float(mesh.bounds[0][0]) - 2 * sa.PITCH, float(mesh.bounds[0][1]) - 2 * sa.PITCH
    xmax, ymax = float(mesh.bounds[1][0]) + 2 * sa.PITCH, float(mesh.bounds[1][1]) + 2 * sa.PITCH
    nx = int(math.ceil((xmax - xmin) / sa.PITCH)); ny = int(math.ceil((ymax - ymin) / sa.PITCH))
    n = max(1, int(round((zmax - zmin) / sa.DZ)))
    zs = zmin + (np.arange(n) + 0.5) * sa.DZ
    areas, ovs = [], []
    prev = None
    for z in zs:
        polys = sa.section_polys_world(mesh, z)
        areas.append(float(sum(p.area for p in polys)))
        mask = sa.polys_mask(polys, xmin, ymin, nx, ny) if polys else np.zeros((nx, ny), bool)
        ov = 0.0
        if prev is not None and prev.any() and mask.any():
            uns = mask & ~sa.ndimage.binary_dilation(prev, iterations=1)
            if uns.any():
                ulab, un = sa.ndimage.label(uns)
                uedt = sa.ndimage.distance_transform_edt(uns) * sa.PITCH
                for k in range(1, un + 1):
                    comp = ulab == k
                    if float(uedt[comp].max()) >= sa.BRIDGE_R:
                        ov += float(comp.sum()) * sa.PITCH * sa.PITCH
        ovs.append(ov)
        prev = mask
    return zs, areas, ovs


def part_stats(data):
    out = {}
    for pid in ORDER:
        recs = [data[f"{pid}/{t}"] for t in TOOLS if f"{pid}/{t}" in data and data[f"{pid}/{t}"].get("load_ok")]
        if not recs:
            continue
        def mean(k):
            vals = [r[k] for r in recs if r.get(k) is not None]
            return float(np.mean(vals)) if vals else None
        tot = mean("unsupported_area_mm2") or 0.0
        ov = mean("overhang_area_mm2") or 0.0
        br = mean("bridge_area_mm2") or 0.0
        out[pid] = {
            "n_tools": len(recs),
            "vol_mean": mean("volume_mm3"), "vol_min": min(r["volume_mm3"] for r in recs), "vol_max": max(r["volume_mm3"] for r in recs),
            "first_mean": mean("first_layer_area_mm2"), "first_min": min(r["first_layer_area_mm2"] for r in recs),
            "first_max": max(r["first_layer_area_mm2"] for r in recs),
            "unsup": tot, "ov": ov, "br": br,
            "unsup_frac": mean("unsupported_frac_of_total_area"),
            "surf_ov": mean("surface_overhang_area_mm2"),
            "thin_frac": mean("thin_frac_of_total_area"),
            "tmin": mean("min_max_inscribed_mm"), "islands": max(r["max_islands"] for r in recs),
            "filament": mean("filament_mm_100pct"),
        }
    return out


def fmt(x, n=1):
    return "–" if x is None else f"{x:,.{n}f}".replace(",", " ")


def write_md(stats, data):
    L = ["# N1 — Schichtweise Druckbarkeitsanalyse (virtueller Slicer)",
         "",
         "**[EIGENE ERKENNTNIS]** Deterministische Schichtanalyse der E16-STL-Dateien (Basisgeometrie, "
         "erster Lauf, alle 7 Tools): horizontale Schnitte alle dz = 0,2 mm, Raster 0,25 mm. "
         "Gemessen werden Auflagefläche der ersten Schicht, nicht gestützte Fläche je Schicht "
         "(Material weiter als dz von der Schicht darunter entfernt → >45°-Überhang), unterteilt in "
         "Brücken (Gestaltradius <5 mm) und echte Überhänge, sowie dünne Bereiche "
         "(morphologisches Öffnen mit 1,0-mm-Scheibe). Das ist ein **Proxy** — kein G-Code, kein "
         "realer Slicer, keine Stützstruktur-Berechnung; die Druckbarkeitsdeutung bleibt `[ANNAHME]`.",
         "",
         "Reproduktion: `.venv/bin/python experiments/slice_analysis.py` (GPU-Session `gpu run -g 0`), "
         "Auswertung `experiments/analyze_slice.py`.",
         "",
         "## Ergebnisse je Bauteil (Mittel über die 7 Tools)",
         "",
         "| Bauteil | Werkzeug-Mittel Vol mm³ | Spannweite Vol % | 1. Schicht mm² | nicht gestützt mm² (%) | davon Überhang | davon Brücke | Oberflächen-Überhang mm² | dünn <1 mm ‰ | Islands max |",
         "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for pid in ORDER:
        if pid not in stats:
            continue
        s = stats[pid]
        spread = 100.0 * (s["vol_max"] - s["vol_min"]) / s["vol_mean"]
        tot_area = s["unsup"] / s["unsup_frac"] if s["unsup_frac"] else None
        L.append(f"| {SHORT[pid]} | {fmt(s['vol_mean'],0)} | {spread:.2f} | {fmt(s['first_mean'],0)} | "
                 f"{fmt(s['unsup'],0)} ({100*(s['unsup_frac'] or 0):.2f} %) | {fmt(s['ov'],0)} | {fmt(s['br'],0)} | "
                 f"{fmt(s['surf_ov'],0)} | {1000*(s['thin_frac'] or 0):.1f} | {s['islands']} |")
    L += ["",
          "## Bewertung",
          "",
          "**[EIGENE ERKENNTNIS]** Die Schichtanalyse ergänzt die binäre `printable`-Proxy-Metrik um "
          "konkrete Druckgeometrie und trennt drei Fälle:",
          "",
          "- **Ohne Stützen druckbar (keine echten Überhänge):** D4 Stufenzahnrad, D5 Pumpenlaufrad, "
          "D7 Kettenrad, D11 Evolventenzahnrad (Überhangfläche 0–0,4 mm², nur Rasterartefakte) sowie "
          "D12 Klemmplatte (58–103 mm² flacher Fasen-/Verrundungsauslauf, als Brücke eingestuft). "
          "Die großen Auflageflächen (1 150–3 680 mm²) sichern die Haftung.",
          "- **Brücken statt Stützen:** D6 Faltenfilter (ca. 1 320 mm² an der oberen Endkappe über den "
          "Falten, Gestaltradius <5 mm → brückenfähig bei 2 mm Randbreite) und D10 Stehlager "
          "(500–505 mm² Unterseite des Gehäusezylinders, Spannweite ≤26 mm → klassische Brücke, ggf. "
          "Stützen sinnvoll).",
          "- **Echte Überhänge → Stützen oder Umorientierung nötig:** **D8 Wärmetauscher** "
          "(2 516–2 524 mm²: die obere Rohrplatte Ø60 liegt frei über dem Rohrbündel) und "
          "**D9 Flanschkupplung** (1 374–1 419 mm²: der obere Flansch Ø50 kragt über dem Hub aus) sind "
          "im Liegendruck NICHT stützenfrei; das war weder aus `spec_ok` noch aus dem bisherigen "
          "Proxy ableitbar. Konstruktiv sauber wäre D8 liegend auf einer Rohrplatte zu drucken "
          "(dann ist die obere Platte eine Brücke) und D9 mit der Achse senkrecht (dann sind beide "
          "Flansche Ringe ohne Überhang) — beides wurde hier noch nicht geslicet.",
          "",
          "**[EIGENE ERKENNTNIS]** Werkzeugvergleich bei identischer Sollgeometrie: Die geslicten "
          "Volumina stimmen über alle 7 Tools bis auf 0,05–0,8 % überein (B-Rep und implizite Felder); "
          "größere Abweichungen zeigen sich in der **Auflagefläche der ersten Schicht** (implizite "
          "Tools xyzcadrs/fuzzy bis zu ~5 % kleiner, weil Marching Cubes bei 0,5 mm Außenkanten "
          "abrundet) und bei D6 im nicht gestützten Bereich (implizit 1 176 vs. ~1 325 mm², ~11 % "
          "weniger — glattere Faltenkanten). Für Druckbarkeitsaussagen ist die Auflösung impliziter "
          "Felder also ein messbarer Faktor, für die Werkzeugwahl aber nicht entscheidend.",
          "",
          "## Einordnung und Grenzen",
          "- dz = 0,2 mm ist eine typische Schichthöhe, aber kein G-Code: Dünnwand-/Brückenschwellen "
          "sind Heuristiken (1,0 mm bzw. 5 mm Radius), keine FEA/Slicer-Regeln (`[ANNAHME]`).",
          "- Die Überhang-Schwelle entspricht 45° (Lateraldistanz dz pro Schicht); ein Pixel "
          "Dilatation entspricht 0,25 mm statt 0,20 mm — leichte Überschätzung der Stützbarkeit.",
          "- Nur Basisgeometrie, nicht die Varianten; die Werte je Tool variieren um ±0,2 % "
          "(Mittelwerttabelle in `experiments/results/n1_slice.json`, 63 Datensätze).",
          "- Nächster Schritt wäre ein echter Slicer-Lauf (CuraEngine/PrusaSlicer fehlen in der "
          "Umgebung) mit Stützstruktur-Volumen und Druckzeit.",
          ""]
    open(os.path.join(ROOT, "docs", "SLICER_VALIDATION.md"), "w").write("\n".join(L))


def render_figure(stats, data):
    W, H = 1500, 880
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)
    d.text((30, 18), "N1 Schichtweise Druckbarkeitsanalyse (virtueller Slicer, dz=0,2 mm) — E16 D4–D12, Mittel über 7 Tools",
           font=rf.FONT(23, True), fill=rf.DARK)
    d.text((30, 52), "Nicht gestützte Fläche je Schicht (>45°-Überhang, Material > dz von der Schicht darunter entfernt); "
                     "Rest der Fläche trägt/brückt. Proxy ohne G-Code/echten Slicer.", font=rf.FONT(14), fill=(70, 70, 70))
    # Left: horizontal stacked bars
    x0, y0, bw, bh, gap = 250, 146, 520, 34, 16
    d.text((30, 84), "Nicht gestützte Fläche (Anteil der geschnittenen Gesamtfläche, %)", font=rf.FONT(15, True), fill=rf.DARK)
    maxpct = 0.1
    pcts = {}
    for pid in ORDER:
        if pid not in stats:
            continue
        s = stats[pid]
        pcts[pid] = 100 * (s["unsup_frac"] or 0)
        maxpct = max(maxpct, pcts[pid])
    scale = bw / maxpct
    for i, pid in enumerate([p for p in ORDER if p in stats]):
        s = stats[pid]
        y = y0 + i * (bh + gap)
        d.text((30, y + 6), SHORT[pid], font=rf.FONT(15, True), fill=rf.DARK)
        tot_area = s["unsup"] / s["unsup_frac"] if s["unsup_frac"] else 0
        ovp = 100 * s["ov"] / tot_area if tot_area else 0
        brp = 100 * s["br"] / tot_area if tot_area else 0
        d.rectangle((x0, y, x0 + bw, y + bh), outline=(220, 220, 220))
        d.rectangle((x0, y, x0 + ovp * scale, y + bh), fill=(200, 60, 50))
        d.rectangle((x0 + ovp * scale, y, x0 + (ovp + brp) * scale, y + bh), fill=(235, 160, 60))
        d.text((x0 + bw + 10, y + 8), f"{pcts[pid]:.2f} %  (Überhang {s['ov']:.0f} · Brücke {s['br']:.0f} mm²)",
               font=rf.FONT(13), fill=(60, 60, 60))
    ly = y0 - 32
    d.rectangle((x0, ly, x0 + 16, ly + 14), fill=(200, 60, 50)); d.text((x0 + 22, ly), "echter Überhang (Stütze nötig)", font=rf.FONT(12), fill=rf.DARK)
    d.rectangle((x0 + 250, ly, x0 + 266, ly + 14), fill=(235, 160, 60)); d.text((x0 + 272, ly), "Brücke (Radius <5 mm)", font=rf.FONT(12), fill=rf.DARK)
    # Right: layer area profiles for D8, D9, D6
    profs = [("D8_waermetauscher", "freecad", 136, "D8 Wärmetauscher: obere Rohrplatte als Überhang"),
             ("D9_flanschkupplung", "freecad", 376, "D9 Flanschkupplung: oberer Flansch als Überhang"),
             ("D6_filter", "freecad", 616, "D6 Faltenfilter: obere Kappe als Brücke")]
    px0, pw, ph = 860, 590, 170
    for pid, tool, py, title in profs:
        stl = os.path.join(sa.RUN_DIR, pid, tool, "base_0", "out.stl")
        zs, areas, ovs = layer_profile(stl)
        if not areas:
            continue
        d.text((px0, py - 26), title, font=rf.FONT(14, True), fill=rf.DARK)
        zmax = zs[-1] + 1e-9; amax = max(areas) * 1.05
        d.rectangle((px0, py, px0 + pw, py + ph), outline=(200, 200, 200))
        pts = [(px0 + pw * z / zmax, py + ph - ph * a / amax) for z, a in zip(zs, areas)]
        d.line(pts, fill=(40, 80, 160), width=2)
        for z, a, ov in zip(zs, areas, ovs):
            if ov > 0:
                x = px0 + pw * z / zmax
                x2 = px0 + pw * (z + sa.DZ) / zmax
                d.rectangle((x, py + 2, x2, py + ph - 2), fill=(250, 215, 210))
        d.text((px0 + 6, py + 4), f"Fläche je Schicht max {amax/1.05:,.0f} mm²".replace(",", " "), font=rf.FONT(11), fill=(80, 80, 80))
        d.text((px0 + pw - 60, py + ph + 4), f"z bis {zmax:.0f} mm", font=rf.FONT(11), fill=(80, 80, 80))
    d.text((30, H - 44), "Befund: D8 (2 516 mm²) und D9 (1 374–1 419 mm²) haben echte Überhänge und brauchen Stützen oder Umorientierung; "
                         "D6/D10 sind Brücken, D4/D5/D7/D11/D12 sind weitgehend stützenfrei. Details: docs/SLICER_VALIDATION.md",
           font=rf.FONT(13), fill=(60, 60, 60))
    out = os.path.join(ROOT, "publication", "figures", "fig_n1_slicer.png")
    img.save(out, optimize=True)
    print("wrote", out, img.size)


def main():
    data = json.load(open(RES))
    stats = part_stats(data)
    write_md(stats, data)
    render_figure(stats, data)
    print("parts", len(stats))


if __name__ == "__main__":
    main()
