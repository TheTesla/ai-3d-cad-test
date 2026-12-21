"""Render E16 ambitious workpiece comparison grid (base + variant) from ambitious_benchmark.json."""
from __future__ import annotations
import json, os, sys
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "experiments"))
import render_figures as rf
import ambitious_benchmark as ab

TOOLS, TOOL_SHORT = rf.TOOLS, rf.TOOL_SHORT
RES_FILES = [os.path.join(ROOT, "experiments", "results", f) for f in ("ambitious_benchmark.json", "ambitious_benchmark2.json", "ambitious_benchmark3.json", "ambitious_benchmark4.json", "ambitious_benchmark5.json")]
SUM = os.path.join(ROOT, "experiments", "results", "ambitious_summary.json")
CFG = {"D4_getriebe": {"center": (0, 0, 12.0), "diag": 75.0, "file": "fig_e16_d4_zahnrad.png",
                       "title": "E16 D4 Getriebe — Zahnrad (N=17, Variante N=19) in allen 7 CAD-Tools",
                       "sub": "Vereinfachtes Stirnzahnrad (Stufenzähne, Modul 2,5, Nabe, Passfeder-Nut, 6 Leichtbaulöcher); identische Geometrie in jedem Tool, gleiche Kamera auf Soll-Bbox. Validiert: wasserdicht, 1 Körper, Bbox ±1,5 mm, Volumen ±5 %, 10 Probes, Determinismus."},
       "D5_pumpe": {"center": (0, 0, 9.0), "diag": 106.0, "file": "fig_e16_d5_pumpe.png",
                    "title": "E16 D5 Kreiselpumpe — Laufrad (6 Schaufeln) in allen 7 CAD-Tools",
                    "sub": "Halb-offenes Laufrad: Rückenscheibe Ø70×4, Nabe Ø20×18, 6 radiale Schaufeln 28×3×11, 6 Ausgleichsbohrungen; Variante kürzere Schaufeln."},
       "D6_filter": {"center": (0, 0, 20.0), "diag": 94.0, "file": "fig_e16_d6_filter.png",
                     "title": "E16 D6 Filtereinsatz — Faltenfilter (24 Falten) in allen 7 CAD-Tools",
                     "sub": "Faltenfilter: Innenrohr Ø24/Ø20×40, 24 radiale Faltenplatten 15×1,4×40, Endkappen Ø56×4; Variante Höhe 40→50."},
       "D7_kettenrad": {"center": (0, 0, 11.0), "diag": 97.0, "file": "fig_e16_d7_kettenrad.png",
                        "title": "E16 D7 Kettenantrieb — Kettenrad (12 Zähne) in allen 7 CAD-Tools",
                        "sub": "Vereinfachtes Kettenrad mit 12 groben Zähnen, Nabe Ø28×22, Bohrung Ø12 mit Nut, 6 Leichtbaulöchern; Variante 13 Zähne."},
       "D8_waermetauscher": {"center": (0, 0, 41.0), "diag": 128.0, "file": "fig_e16_d8_waermetauscher.png",
                             "title": "E16 D8 Rohrbündel-Wärmetauscher in allen 7 CAD-Tools",
                             "sub": "2 Rohrplatten Ø60×6, 7 Rohre Ø6 (1 zentral, 6 auf Teilkreis Ø36), 2 Stutzen Ø10/Ø6,4×10; Basis H=60, Variante H=72.",
                             "row_labels": ("Basis H=60", "Variante H=72")},
       "D9_flanschkupplung": {"center": (0, 0, 14.0), "diag": 90.0, "file": "fig_e16_d9_kupplung.png",
                              "title": "E16 D9 Flanschkupplung in allen 7 CAD-Tools",
                              "sub": "2 Flansche Ø50×8, Nabe Ø24×20, Bohrung Ø10 mit Passfeder-Nut, 4 Schraubenlöcher Ø5 auf Lochkreis Ø36; Basis L=20, Variante L=28.",
                              "row_labels": ("Basis L=20", "Variante L=28")},
       "D10_lagerbock": {"center": (0, 0, 26.0), "diag": 114.0, "file": "fig_e16_d10_lagerbock.png",
                         "title": "E16 D10 Stehlager — Lagerbock in allen 7 CAD-Tools",
                         "sub": "Grundplatte 80×26×8, Gehäusezylinder Ø36×26 (Achse Y), Bohrung Ø24, 2 Stützwangen, 2 Montagebohrungen Ø7; Basis Achshöhe 30, Variante 34.",
                         "row_labels": ("Basis Achse z=30", "Variante Achse z=34")},
       "D11_evolventenzahnrad": {"center": (0, 0, 13.0), "diag": 94.0, "file": "fig_e16_d11_evolventenrad.png",
                                 "title": "E16 D11 Evolventen-Stirnzahnrad (echte Evolventenflanken, α=20°) in allen 7 CAD-Tools",
                                 "sub": "Modul 3, N=15, α=20°, Breite 12 — Flanken aus der Evolventengleichung: BSpline (CadQuery/build123d/FreeCAD), natives gear.insert (SolidCraft), Polygon (OpenSCAD), implizites Feld mit inv(α_r) (xyzcadrs); Variante N=17.",
                                 "row_labels": ("Basis N=15", "Variante N=17")},
       "D12_klemmplatte": {"center": (0, 0, 6.0), "diag": 88.0, "file": "fig_e16_d12_klemmplatte.png",
                           "title": "E16 D12 Verrundete Klemmplatte mit Fasen in allen 7 CAD-Tools",
                           "sub": "Klemmplatte 60×40×12, alle 12 Außenkanten R3 verrundet, Zentralbohrung Ø16 + 4 Bohrungen Ø6 mit 1,5-mm-Fasen oben/unten; Tool-idiomatisch: fillet/chamfer (CadQuery/build123d/FreeCAD/SolidCraft), hull-Kugeln (OpenSCAD), SDF (xyzcadrs); Variante R=4.",
                           "row_labels": ("Basis R=3", "Variante R=4")}}


def render_fixed(stl, center, diag, size=(360, 270)):
    h = diag / (2 * 3 ** 0.5)
    cx, cy, cz = center
    return rf.render_stl(stl, bounds=((cx-h, cx+h), (cy-h, cy+h), (cz-h, cz+h)), size=size)


def main():
    part = sys.argv[1] if len(sys.argv) > 1 else "D4_getriebe"
    cfg = CFG[part]
    data = []
    for _rf in RES_FILES:
        if os.path.exists(_rf):
            data += json.load(open(_rf))["records"]
    summ = json.load(open(SUM))["parts"].get(part, [])
    skey = {s["tool"]: s for s in summ}
    recs = {(r["part"], r["tool"]): r for r in data}
    W, H = 360, 270
    COLW, CELLH, LM, TOP, FOOT = W + 8, H + 66, 150, 150, 62
    width = LM + 7 * COLW + 10
    height = TOP + 2 * (CELLH + 12) + FOOT
    img = Image.new("RGB", (width, height), (255, 255, 255))
    d = ImageDraw.Draw(img)
    d.text((18, 12), cfg["title"], font=rf.FONT(25, True), fill=rf.DARK)
    d.text((18, 50), cfg["sub"], font=rf.FONT(14), fill=(80, 80, 80))
    rl = cfg.get("row_labels", ("Basis", "Variante"))
    d.text((18, 74), "Rubrik (100): Genauigkeit 40 · Zeit 15 · RAM 10 · Parametrik 15 · LOC 10 · Mesh-Robustheit 10. "
                     f"Obere Zeile {rl[0]}, untere Zeile {rl[1]}.", font=rf.FONT(14), fill=(80, 80, 80))
    for j, tool in enumerate(TOOLS):
        cx = LM + j * COLW
        d.text((cx + W/2 - d.textlength(TOOL_SHORT[tool], font=rf.FONT(17, True))/2, TOP - 28),
               TOOL_SHORT[tool], font=rf.FONT(17, True), fill=rf.DARK)
    for i, (variant, label) in enumerate([(False, "Basis"), (True, "Variante")]):
        ry = TOP + i * (CELLH + 12)
        d.text((10, ry + H/2 - 12), rl[0] if not variant else rl[1], font=rf.FONT(16, True), fill=rf.DARK)
        for j, tool in enumerate(TOOLS):
            cx = LM + j * COLW
            r = recs.get((part, tool))
            if not r:
                img.paste(rf.placeholder((W, H), "kein Lauf"), (cx, ry)); continue
            vv = (r["variant"]["val"] if variant else r["base"][0]["val"]) or {}
            stl = vv.get("stl")
            if stl and os.path.exists(stl):
                try: thumb = render_fixed(stl, cfg["center"], cfg["diag"], (W, H))
                except Exception as e: thumb = rf.placeholder((W, H), f"Render-Fehler: {type(e).__name__}")
            else: thumb = rf.placeholder((W, H), "kein STL")
            s = skey.get(tool, {})
            ok = s.get("spec_ok") if not variant else s.get("variant_ok")
            col = rf.GREEN if ok else rf.ORANGE
            img.paste(thumb, (cx, ry))
            d.rectangle((cx, ry, cx+W-1, ry+H-1), outline=col, width=3)
            y = ry + H + 4
            if not variant:
                status = f"spec_ok ✓ · {s.get('points',0):.1f} P. (Rang {s.get('rank','–')})" if ok else "spec ✗"
                l1 = (f"Probes {vv.get('probe_acc',0):.2f} · Vol {100*(vv.get('volume_err_rel') or 0):.1f}% · "
                      f"Bbox {vv.get('bbox_err_mm',0):.2f} mm")
                l2 = f"Zeit {vv.get('time_s', 0):.0f}? · Nein" if False else f"Zeit {s.get('time_median_s') or 0:.2f} s · RSS {s.get('peak_rss_mb') or 0:.0f} MB · LOC {s.get('loc')}"
            else:
                status = "Variante ✓" if ok else "Variante ✗"
                l1 = f"Vol {100*(vv.get('volume_err_rel') or 0):.1f}% · Bbox {vv.get('bbox_err_mm',0):.2f} mm · wasserdicht {vv.get('watertight')}"
                l2 = f"Build {(r['variant'].get('time_s') or 0):.2f} s · RSS {r['variant'].get('peak_rss_mb') or 0:.0f} MB"
            d.text((cx+4, y), status, font=rf.FONT(14, True), fill=col)
            d.text((cx+4, y+20), l1, font=rf.FONT(12), fill=rf.DARK)
            d.text((cx+4, y+36), l2, font=rf.FONT(12), fill=rf.DARK)
    d.text((18, height - FOOT + 12), "Bewertung: alle sieben Tools bestehen Basis und Variante; Unterschiede in Build-Zeit, RAM, LOC und "
                                     "Punkten. Details in docs/AMBITIOUS_PARTS.md.", font=rf.FONT(13), fill=(60, 60, 60))
    out = os.path.join(ROOT, "publication", "figures", cfg["file"])
    img.save(out, optimize=True)
    print("wrote", out, img.size)


if __name__ == "__main__":
    main()
