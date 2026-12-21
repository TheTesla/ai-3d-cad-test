"""Render E12 (LLMs on complex D1 bearing block) 2x7 comparison figure."""
from __future__ import annotations
import json, os, sys
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "experiments"))
import render_figures as rf

RES = os.path.join(ROOT, "experiments", "results", "complex_llm.jsonl")
FIG = os.path.join(ROOT, "publication", "figures", "fig_e12_llm_d1.png")
TOOLS = rf.TOOLS
TOOL_SHORT = rf.TOOL_SHORT
MODELS = ["glm", "deepseek"]
MODEL_LABEL = {"glm": "GLM-5.3-Flash", "deepseek": "DeepSeek-V4.1-Flash"}
CENTER = (0.0, 0.0, 20.0)
DIAG = 96.2


def render_fixed(stl, size=(360, 270)):
    h = DIAG / (2 * 3 ** 0.5)
    cx, cy, cz = CENTER
    bounds = ((cx - h, cx + h), (cy - h, cy + h), (cz - h, cz + h))
    return rf.render_stl(stl, bounds=bounds, size=size)


def main():
    rows = {}
    for line in open(RES):
        if line.strip():
            r = json.loads(line)
            rows[(r["tool"], r["model"])] = r
    W, H = 360, 270
    COLW, CELLH, LM, TOP, FOOT = W + 8, H + 66, 150, 148, 66
    width = LM + 7 * COLW + 10
    height = TOP + 2 * (CELLH + 12) + FOOT
    img = Image.new("RGB", (width, height), (255, 255, 255))
    d = ImageDraw.Draw(img)
    d.text((18, 12), "E12 Sprachmodelle auf komplexem D1-Lagerbock — alle 7 Tools", font=rf.FONT(26, True), fill=rf.DARK)
    d.text((18, 50), "Single-Shot, T=0,2, max_tokens 32768, Rollen-Prompt + verifiziertes Cheatsheet, kein Repair. "
                     "Validierung identisch zu E11-D1 (Bbox ±1,5 mm, Volumen ±5 %, 14 Probes).",
           font=rf.FONT(14), fill=(80, 80, 80))
    d.text((18, 74), "Anders als in E1 (einfache Teile, GLM 10/21): hier besteht GLM 7/7, DeepSeek 6/7 — "
                     "der einzige Fehler ist ein OpenSCAD-Doppelkörper (Bohrungen zugedeckt).", font=rf.FONT(14), fill=(80, 80, 80))
    lx = 18
    for label, col in [("spec_ok", rf.GREEN), ("build_ok, spec ✗", rf.ORANGE), ("Build/STL ✗", rf.RED)]:
        d.rectangle((lx, 102, lx + 16, 118), fill=col)
        d.text((lx + 22, 102), label, font=rf.FONT(14), fill=rf.DARK)
        lx += 30 + int(d.textlength(label, font=rf.FONT(14))) + 20
    for j, tool in enumerate(TOOLS):
        cx = LM + j * COLW
        d.text((cx + W / 2 - d.textlength(TOOL_SHORT[tool], font=rf.FONT(17, True)) / 2, TOP - 28),
               TOOL_SHORT[tool], font=rf.FONT(17, True), fill=rf.DARK)
    for i, model in enumerate(MODELS):
        ry = TOP + i * (CELLH + 12)
        d.text((10, ry + H / 2 - 12), MODEL_LABEL[model].split("-")[0], font=rf.FONT(18, True), fill=rf.DARK)
        d.text((10, ry + H / 2 + 12), model, font=rf.FONT(14), fill=(90, 90, 90))
        for j, tool in enumerate(TOOLS):
            cx = LM + j * COLW
            r = rows.get((tool, model))
            if not r:
                img.paste(rf.placeholder((W, H), "kein Lauf"), (cx, ry))
                continue
            v = r.get("final_val") or {}
            stl = os.path.join(r["run_dir"], "attempt_0", "out.stl")
            if os.path.exists(stl):
                try:
                    thumb = render_fixed(stl, (W, H))
                except Exception as e:
                    thumb = rf.placeholder((W, H), f"Render-Fehler: {type(e).__name__}")
            else:
                thumb = rf.placeholder((W, H), "kein STL")
            ok = bool(r.get("spec_ok"))
            col = rf.GREEN if ok else (rf.ORANGE if r.get("final_error_class") not in ("syntax", "api", "runtime", "parse", "no_output") else rf.RED)
            img.paste(thumb, (cx, ry))
            d.rectangle((cx, ry, cx + W - 1, ry + H - 1), outline=col, width=3)
            y = ry + H + 4
            status = "spec_ok ✓" if ok else f"✗ {r.get('final_error_class')}"
            d.text((cx + 4, y), status, font=rf.FONT(14, True), fill=col)
            vol = v.get("volume_err_rel")
            l1 = f"Probes {v.get('probe_acc', 0):.2f} · Vol {100*vol:.1f}% · Bbox {v.get('bbox_err_mm', 0):.2f} mm" if vol is not None else "keine Metriken"
            l2 = f"Tokens {r.get('tokens_total') or 0} · Modell {r.get('latency_total_s') or 0:.1f} s · Build {(r.get('final_run') or {}).get('time_s') or 0:.1f} s"
            d.text((cx + 4, y + 20), l1, font=rf.FONT(12), fill=rf.DARK)
            d.text((cx + 4, y + 36), l2, font=rf.FONT(12), fill=rf.DARK)
    d.text((18, height - FOOT + 12), "Bewertung: identische D1-Spezifikation für beide Modelle und alle Tools; "
                                     "Details in docs/COMPLEX_LLM.md. n=7 je Modell, keine Signifikanzaussage.",
           font=rf.FONT(13), fill=(60, 60, 60))
    d.text((18, height - FOOT + 32), "Frame-Farbe = Spez-Status (grün spec_ok, orange semantischer Geometriefehler, "
                                     "rot Build-/Parse-Fehler).", font=rf.FONT(12), fill=(110, 110, 110))
    img.save(FIG, optimize=True)
    print("wrote", FIG, img.size)


if __name__ == "__main__":
    main()
