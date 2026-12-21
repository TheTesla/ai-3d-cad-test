"""Render E11 complex-workpiece comparison figures (STL grid + discipline score matrix).

Run: xvfb-run -a .venv/bin/python experiments/render_complex_figures.py
Needs experiments/results/complex_benchmark.json and complex_summary.json.
"""
from __future__ import annotations
import json, os, sys
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "experiments"))
import render_figures as rf  # VTK helpers, fonts, colors

RES = os.path.join(ROOT, "experiments", "results")
FIGDIR = os.path.join(ROOT, "publication", "figures")
TOOLS = rf.TOOLS
TOOL_SHORT = rf.TOOL_SHORT
PARTS = ["D1_lagerbock", "D2_gehaeuse", "D3_griff"]
PART_LABEL = {"D1_lagerbock": "D1 Lagerbock — Mechanik", "D2_gehaeuse": "D2 Gehäuse — Elektronik",
              "D3_griff": "D3 Griff — Organik"}
DISC = {"D1_lagerbock": "Mechanik / Präzision", "D2_gehaeuse": "Elektronik / Gehäuse",
        "D3_griff": "Organik / Freiform"}
CENTER = {"D1_lagerbock": (0.0, 0.0, 20.0), "D2_gehaeuse": (3.0, 0.0, 17.5), "D3_griff": (0.0, 0.0, 21.75)}
DIAG = {"D1_lagerbock": 96.2, "D2_gehaeuse": 118.8, "D3_griff": 65.0}


def render_fixed(stl, part, size=(360, 270)):
    cx, cy, cz = CENTER[part]
    diag = DIAG[part]
    # adapt camera via render_figures.render_stl with a synthetic bounds tuple centered appropriately
    # bounds tuple = ((x0,x1),(y0,y1),(z0,z1)) whose center is (cx,cy,cz) and diag matches
    dx = DIAG[part] * 0.58
    # render_stl computes diag from bounds; choose box around center with matching diagonal
    # use cube half-size h so that diagonal = 2*sqrt(3)*h -> h = diag/(2*sqrt3)
    h = diag / (2 * 3 ** 0.5)
    bounds = ((cx - h, cx + h), (cy - h, cy + h), (cz - h, cz + h))
    return rf.render_stl(stl, bounds=bounds, size=size)


def fig_grid(records, summary):
    by_key = {(r["part"], r["tool"]): r for r in records}
    sum_key = {(s["part"], s["tool"]): s for p in summary["by_part"].values() for s in p}
    W, H = 360, 270
    COLW, CELLH, LM, TOP, FOOT = W + 8, H + 64, 150, 148, 62
    width = LM + 7 * COLW + 10
    height = TOP + 3 * (CELLH + 12) + FOOT
    img = Image.new("RGB", (width, height), (255, 255, 255))
    d = ImageDraw.Draw(img)
    d.text((18, 12), "E11 Komplexe Werkstücke — 3 Disziplinen × alle 7 CAD-Tools", font=rf.FONT(26, True), fill=rf.DARK)
    d.text((18, 50), "Referenzmodelle von mir in jedem Tool parametrisch implementiert; gleiche Kamera je Werkstück "
                     "(zentriert auf Soll-Bbox). Status/Punkte deterministisch aus experiments/results/complex_summary.json.",
           font=rf.FONT(14), fill=(80, 80, 80))
    d.text((18, 74), "Punkte-Rubrik (100): Genauigkeit 40 · Build-Zeit 15 · RAM 10 · Parametrik 15 · LOC 10 · "
                     "Mesh-Robustheit 10. Alle 7 Tools in jeder Zeile bewertet.", font=rf.FONT(14), fill=(80, 80, 80))
    lx = 18
    for label, col in [("spec_ok", rf.GREEN), ("build_ok, spec ✗", rf.ORANGE), ("kein/ungültiges STL", rf.RED)]:
        d.rectangle((lx, 102, lx + 16, 118), fill=col)
        d.text((lx + 22, 102), label, font=rf.FONT(14), fill=rf.DARK)
        lx += 30 + int(d.textlength(label, font=rf.FONT(14))) + 20
    for j, tool in enumerate(TOOLS):
        cx = LM + j * COLW
        d.text((cx + W / 2 - d.textlength(TOOL_SHORT[tool], font=rf.FONT(17, True)) / 2, TOP - 28),
               TOOL_SHORT[tool], font=rf.FONT(17, True), fill=rf.DARK)
    for i, part in enumerate(PARTS):
        ry = TOP + i * (CELLH + 12)
        lines = PART_LABEL[part].split(" — ")
        d.text((10, ry + H / 2 - 26), lines[0], font=rf.FONT(16, True), fill=rf.DARK)
        d.text((10, ry + H / 2 - 4), lines[1], font=rf.FONT(14), fill=(80, 80, 80))
        for j, tool in enumerate(TOOLS):
            cx = LM + j * COLW
            rec = by_key.get((part, tool))
            s = sum_key.get((part, tool), {})
            if not rec:
                img.paste(rf.placeholder((W, H), "kein Lauf"), (cx, ry))
                continue
            v = (rec["base"][0].get("val") or {})
            stl = v.get("stl")
            if stl and os.path.exists(stl) and v.get("stl_exists"):
                try:
                    thumb = render_fixed(stl, part, (W, H))
                except Exception as e:
                    thumb = rf.placeholder((W, H), f"Render-Fehler: {type(e).__name__}")
            else:
                thumb = rf.placeholder((W, H), "kein STL")
            status = "spec_ok ✓" if s.get("spec_ok") else (
                "build_ok, spec ✗" if s.get("build_ok") else "Build ✗")
            col = rf.GREEN if s.get("spec_ok") else (rf.ORANGE if s.get("build_ok") else rf.RED)
            img.paste(thumb, (cx, ry))
            d.rectangle((cx, ry, cx + W - 1, ry + H - 1), outline=col, width=3)
            y = ry + H + 4
            d.text((cx + 4, y), f"{status} · {s.get('points', 0):.1f} P. (Rang {s.get('rank', '–')})",
                   font=rf.FONT(14, True), fill=col)
            vol = s.get("volume_err_rel")
            l1 = f"Probes {s.get('probe_acc', 0):.2f} · Vol {100*vol:.1f}% · Bbox {s.get('bbox_err_mm', 0):.2f} mm" if vol is not None else ""
            l2 = f"Zeit {s.get('time_median_s') or 0:.2f} s · RSS {s.get('peak_rss_mb') or 0:.0f} MB · LOC {s.get('loc')} · Var {'✓' if s.get('variant_ok') else '✗'}"
            d.text((cx + 4, y + 20), l1, font=rf.FONT(12), fill=rf.DARK)
            d.text((cx + 4, y + 36), l2, font=rf.FONT(12), fill=rf.DARK)
    d.text((18, height - FOOT + 12),
           "Bewertung: Punkte je Disziplin aus deterministischer Prüfung, Build-Zeit, RAM, Parametrik, LOC und Mesh-Robustheit; "
           "Details in docs/COMPLEX_BENCHMARK.md.", font=rf.FONT(13), fill=(60, 60, 60))
    d.text((18, height - FOOT + 32),
           "Frame-Farbe = Spez-Status (grün spec_ok, orange build_ok aber Spec-Fehler, rot Build/STL-Fehler); "
           "keine ästhetische Bewertung.", font=rf.FONT(12), fill=(110, 110, 110))
    out = os.path.join(FIGDIR, "fig_e11_complex.png")
    img.save(out, optimize=True)
    print("wrote", out, img.size)


def fig_scores(summary):
    overall = summary["overall"]
    tools_sorted = [o["tool"] for o in overall]
    by_key = {(s["part"], s["tool"]): s for p in summary["by_part"].values() for s in p}
    cell_w, cell_h = 165, 74
    left, top, right, bottom = 220, 130, 180, 110
    width = left + cell_w * len(tools_sorted) + right
    height = top + cell_h * 4 + bottom
    img = Image.new("RGB", (width, height), (255, 255, 255))
    d = ImageDraw.Draw(img)
    d.text((18, 14), "E11 Ergebnis-Matrix — Punkte je Disziplin (100-Punkte-Rubrik)", font=rf.FONT(24, True), fill=rf.DARK)
    d.text((18, 48), "Alle sieben Tools wurden in allen drei Disziplinen gebaut und deterministisch geprüft; "
                     "Spalten nach Gesamtmittel sortiert.", font=rf.FONT(14), fill=(70, 70, 70))
    for j, tool in enumerate(tools_sorted):
        x = left + j * cell_w
        d.rectangle((x + 4, top - 54, x + cell_w - 4, top - 10), fill=(242, 242, 242))
        d.text((x + 14, top - 46), TOOL_SHORT[tool], font=rf.FONT(15, True), fill=rf.DARK)
        d.text((x + 14, top - 26), f"Ø {overall[j]['mean']:.1f} P.", font=rf.FONT(13), fill=(70, 70, 70))
    def cell_color(pts):
        if pts >= 85:
            return (46, 125, 50)
        if pts >= 70:
            return (102, 187, 106)
        if pts >= 55:
            return (255, 213, 79)
        if pts >= 35:
            return (255, 152, 0)
        return (198, 40, 40)
    for i, part in enumerate(PARTS):
        y = top + i * cell_h
        d.text((18, y + 18), DISC[part].split(" / ")[0], font=rf.FONT(16, True), fill=rf.DARK)
        d.text((18, y + 40), DISC[part].split(" / ")[1], font=rf.FONT(13), fill=(80, 80, 80))
        for j, tool in enumerate(tools_sorted):
            s = by_key[(part, tool)]
            x = left + j * cell_w
            col = cell_color(s["points"])
            d.rectangle((x + 4, y + 4, x + cell_w - 4, y + cell_h - 4), fill=col)
            tc = (255, 255, 255) if s["points"] >= 70 or s["points"] < 35 else rf.DARK
            txt = f"{s['points']:.1f}"
            d.text((x + cell_w / 2 - d.textlength(txt, font=rf.FONT(20, True)) / 2, y + 14), txt,
                   font=rf.FONT(20, True), fill=tc)
            sub = f"Rang {s['rank']} · {'spec_ok' if s['spec_ok'] else ('build' if s['build_ok'] else 'fail')}"
            d.text((x + cell_w / 2 - d.textlength(sub, font=rf.FONT(11)) / 2, y + 44), sub,
                   font=rf.FONT(11), fill=tc if s["points"] >= 70 or s["points"] < 35 else (60, 60, 60))
    y = top + 3 * cell_h
    d.rectangle((4, y + 4, left + cell_w * len(tools_sorted) + 4, y + cell_h - 4), fill=(245, 245, 245))
    d.text((18, y + 22), "Gesamt (Ø / Siege)", font=rf.FONT(16, True), fill=rf.DARK)
    for j, o in enumerate(overall):
        x = left + j * cell_w
        txt = f"Ø {o['mean']:.1f} · {o['wins']}× #1"
        d.text((x + cell_w / 2 - d.textlength(txt, font=rf.FONT(15, True)) / 2, y + 24), txt,
               font=rf.FONT(15, True), fill=rf.DARK)
    d.text((18, height - 66), "Punkte: Genauigkeit 40 (Probes/Bbox/Volumen) + Zeit 15 + RAM 10 + Parametrik 15 + "
                              "LOC 10 + Mesh-Robustheit 10. Organik-Glätte separat in docs/COMPLEX_BENCHMARK.md.",
           font=rf.FONT(13), fill=(70, 70, 70))
    d.text((18, height - 44), "D1 Mechanik: Lagerbock (Bohrungen, Rippen, Querbohrung) · D2 Elektronik: Gehäuse "
                              "(Bossen, Schlitze, Kühlrippen) · D3 Organik: Griff (Kugel-/SDF-Blends).",
           font=rf.FONT(12), fill=(110, 110, 110))
    out = os.path.join(FIGDIR, "fig_e11_scores.png")
    img.save(out, optimize=True)
    print("wrote", out, img.size)


def main():
    data = json.load(open(os.path.join(RES, "complex_benchmark.json")))
    summary = json.load(open(os.path.join(RES, "complex_summary.json")))
    os.makedirs(FIGDIR, exist_ok=True)
    fig_grid(data["records"], summary)
    fig_scores(summary)


if __name__ == "__main__":
    main()
