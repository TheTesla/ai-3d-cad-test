"""Render comparison figures of generated CAD results (STL) with evaluation labels.

Offscreen rendering uses VTK + Xvfb (login shell, no GPU needed):
    xvfb-run -a .venv/bin/python experiments/render_figures.py

Output: publication/figures/*.png
  fig_e1_T1_rohrhalter.png, fig_e1_T2_gehaeuse.png, fig_e1_T3_osch_flaschenoeffner.png
  fig_e2_repair.png, fig_e9_open_brief.png

Each thumbnail is rendered with the same camera (reference bounding box of the task),
so wrong dimensions/orientations are visible. Labels are derived from runs.jsonl
(final_val / final_error_class) -- no manual judgement.
"""
from __future__ import annotations
import json, os, sys, statistics
from collections import defaultdict

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import matplotlib
FONT_DIR = os.path.join(matplotlib.get_data_path(), "fonts", "ttf")
FONT = lambda size, bold=False: ImageFont.truetype(
    os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"), size)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "experiments", "results")
FIGDIR = os.path.join(ROOT, "publication", "figures")
TOOLS = ["openscad", "cadquery", "build123d", "freecad", "solidcraft", "xyzcadrs", "xyzcadrs_fuzzyometry"]
TOOL_SHORT = {"openscad": "OpenSCAD", "cadquery": "CadQuery", "build123d": "build123d", "freecad": "FreeCAD",
              "solidcraft": "SolidCraft", "xyzcadrs": "xyzcadrs", "xyzcadrs_fuzzyometry": "xyzcadrs+fuzzy"}
MODELS = ["glm", "deepseek"]
MODEL_SHORT = {"glm": "GLM-5.3-Flash", "deepseek": "DeepSeek-V4.1-Flash"}
TASKS = ["T1_rohrhalter", "T2_gehaeuse", "T3_osch_flaschenoeffner"]
TASK_SHORT = {"T1_rohrhalter": "T1 Rohrhalter (Mechanik)",
              "T2_gehaeuse": "T2 Gehäuse (Elektronik)",
              "T3_osch_flaschenoeffner": "T3 OSHW-Flaschenöffner"}

GREEN = (46, 125, 50)
AMBER = (245, 127, 23)
ORANGE = (239, 108, 0)
RED = (198, 40, 40)
GRAY = (120, 120, 120)
DARK = (30, 30, 30)


# ---------------------------------------------------------------- data helpers
def load_rows():
    return [json.loads(l) for l in open(os.path.join(RES, "runs.jsonl"))]


def primary_e1(rows):
    e1 = {r["run_id"]: r for r in rows if r.get("experiment") == "E1"}
    primary, prio = {}, {}
    for rid, r in e1.items():
        if rid.endswith("_v2"):
            base, pr = rid[:-3], 3
        elif rid.endswith("_b32k"):
            base, pr = rid[:-5], 2
        else:
            base, pr = rid, 1
        if base not in primary or pr > prio.get(base, 0):
            primary[base] = r
            prio[base] = pr
    return primary


def primary_e2(rows):
    e2 = {}
    for r in rows:
        if r.get("experiment") != "E2":
            continue
        b = r["run_id"][:-3] if r["run_id"].endswith("_v2") else r["run_id"]
        if b not in e2 or r["run_id"].endswith("_v2"):
            e2[b] = r
    return e2


def metrics_of(r):
    v = r.get("final_val") or {}
    run = r.get("final_run") or {}
    build_ok = bool(run.get("exit_code") == 0 and run.get("out_stl_exists"))
    if not v and "build_ok" in (r.get("val") or {}):
        v = r.get("val") or {}
        build_ok = bool(v.get("build_ok"))
    stl = v.get("stl_path")
    if not stl:
        cand = os.path.join(r.get("run_dir", ""), "attempt_0", "out.stl")
        stl = cand if os.path.exists(cand) else None
    return {
        "build": build_ok, "spec": bool(v.get("spec_ok")), "printable": bool(v.get("printable")),
        "func": bool(v.get("functional_ok")), "err": r.get("final_error_class") or "-",
        "probe_acc": v.get("probe_acc"), "probes_correct": v.get("probes_correct"), "probes_total": v.get("probes_total"),
        "bbox_err": v.get("bbox_err_mm"), "vol_err": v.get("volume_err_rel"),
        "overhang": v.get("overhang_frac"), "thick": v.get("min_thickness_mm"),
        "components": v.get("components"), "watertight": v.get("watertight"),
        "bbox": v.get("bbox_mm"), "stl": stl,
        "n_attempts": r.get("n_attempts"), "tokens": r.get("tokens_total"),
    }


def status_of(m):
    if m["func"]:
        return "functional_ok", GREEN
    if m["spec"]:
        return "spec_ok (nicht druckbar)", AMBER
    if m["build"]:
        return f"build_ok, spec ✗ ({m['err']})", ORANGE
    if m["stl"] and os.path.exists(m["stl"]):
        return f"build ✗ ({m['err']})", RED
    return f"kein STL ({m['err']})", RED


def metric_lines(m):
    l1 = []
    if m["probe_acc"] is not None:
        l1.append(f"Probes {m['probes_correct']}/{m['probes_total']} ({m['probe_acc']:.2f})")
    if m["bbox_err"] is not None:
        l1.append(f"Bbox-Fehler {m['bbox_err']:.2f} mm")
    l2 = []
    if m["vol_err"] is not None:
        l2.append(f"Vol-Fehler {100*m['vol_err']:.1f}%")
    if m["overhang"] is not None:
        l2.append(f"Overhang {100*m['overhang']:.1f}%")
    if m["thick"] is not None:
        l2.append(f"Wand {m['thick']:.2f} mm")
    if not l1 and not l2 and m["bbox"]:
        l2.append("Bbox " + "×".join(f"{x:.0f}" for x in m["bbox"]) + " mm")
    return " · ".join(l1), " · ".join(l2)


# ---------------------------------------------------------------- VTK renderer
_vtk = None


def vtk_init():
    global _vtk
    if _vtk is not None:
        return _vtk
    import vtk
    from vtk.util.numpy_support import vtk_to_numpy
    reader = vtk.vtkSTLReader()
    mapper = vtk.vtkPolyDataMapper()
    mapper.SetInputConnection(reader.GetOutputPort())
    actor = vtk.vtkActor()
    actor.SetMapper(mapper)
    prop = actor.GetProperty()
    prop.SetColor(0.72, 0.76, 0.84)
    prop.SetAmbient(0.28)
    prop.SetDiffuse(0.72)
    prop.SetSpecular(0.08)
    prop.SetSpecularPower(20)
    ren = vtk.vtkRenderer()
    ren.AddActor(actor)
    ren.SetBackground(1, 1, 1)
    ren.SetUseDepthPeeling(0)
    win = vtk.vtkRenderWindow()
    win.SetOffScreenRendering(1)
    win.AddRenderer(ren)
    win.SetSize(360, 270)
    w2i = vtk.vtkWindowToImageFilter()
    w2i.SetInput(win)
    w2i.SetInputBufferTypeToRGB()
    w2i.ReadFrontBufferOff()
    _vtk = (vtk, vtk_to_numpy, reader, mapper, actor, ren, win, w2i)
    return _vtk


def ref_bounds(task):
    """Reference STL bounds for a task (consistent camera across cells)."""
    vtk, vtk_to_numpy, reader, mapper, actor, ren, win, w2i = vtk_init()
    p = os.path.join(ROOT, "experiments", "reference_runs", task, "cadquery", "out.stl")
    if not os.path.exists(p):
        for d in TOOLS:
            q = os.path.join(ROOT, "experiments", "reference_runs", task, d, "out.stl")
            if os.path.exists(q):
                p = q
                break
    reader.SetFileName(p)
    reader.Update()
    b = reader.GetOutput().GetBounds()
    return ((b[0], b[1]), (b[2], b[3]), (b[4], b[5]))


def render_stl(path, bounds=None, size=(360, 270)):
    vtk, vtk_to_numpy, reader, mapper, actor, ren, win, w2i = vtk_init()
    win.SetSize(*size)
    reader.SetFileName(path)
    reader.Update()
    if bounds is not None:
        (x0, x1), (y0, y1), (z0, z1) = bounds
        cx, cy, cz = (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2
        diag = float(np.linalg.norm([x1 - x0, y1 - y0, z1 - z0]))
        cam = ren.GetActiveCamera()
        cam.ParallelProjectionOn()
        cam.SetFocalPoint(cx, cy, cz)
        d = np.array([1.0, -1.35, 0.9])
        d = d / np.linalg.norm(d)
        cam.SetPosition(cx + d[0] * diag * 2.5, cy + d[1] * diag * 2.5, cz + d[2] * diag * 2.5)
        cam.SetViewUp(0, 0, 1)
        cam.SetParallelScale(diag * 0.56)
        ren.ResetCameraClippingRange()
    else:
        cam = ren.GetActiveCamera()
        cam.ParallelProjectionOn()
        cam.SetPosition(1, -1.35, 0.9)
        cam.SetViewUp(0, 0, 1)
        ren.ResetCamera()
        cam.Zoom(0.95)
        ren.ResetCameraClippingRange()
    win.Render()
    w2i.Modified()
    w2i.Update()
    img = w2i.GetOutput()
    w, h, _ = img.GetDimensions()
    arr = vtk_to_numpy(img.GetPointData().GetScalars()).reshape(h, w, 3)[::-1].copy()
    return Image.fromarray(arr)


def placeholder(size=(360, 270), text="kein STL"):
    im = Image.new("RGB", size, (247, 247, 247))
    d = ImageDraw.Draw(im)
    f = FONT(20, True)
    bb = d.textbbox((0, 0), text, font=f)
    d.text(((size[0] - (bb[2] - bb[0])) / 2, (size[1] - (bb[3] - bb[1])) / 2), text, font=f, fill=GRAY)
    return im


# ---------------------------------------------------------------- composition
def tile(im, status, metrics, width, tile_h, thumb_w=360, thumb_h=270):
    """One cell: thumbnail + colored status line + metric lines."""
    out = Image.new("RGB", (width, tile_h), (255, 255, 255))
    d = ImageDraw.Draw(out)
    im = im.resize((thumb_w, thumb_h), Image.LANCZOS)
    x0 = (width - thumb_w) // 2
    out.paste(im, (x0, 0))
    l1, l2 = metrics
    f = FONT(13)
    y = thumb_h + 6
    d.text((4, y), status, font=FONT(14, True), fill=status_fill(status))
    if l1:
        d.text((4, y + 20), l1, font=f, fill=DARK)
    if l2:
        d.text((4, y + 37), l2, font=f, fill=DARK)
    return out


def status_fill(status):
    if status.startswith("functional_ok"):
        return GREEN
    if status.startswith("spec_ok"):
        return AMBER
    if status.startswith("build_ok"):
        return ORANGE
    return RED


def fig_e1_task(task, e1):
    W, H = 360, 270
    COLW = W + 8
    CELLH = H + 62
    LM = 130
    TOP = 152
    FOOT = 58
    width = LM + 7 * COLW + 10
    height = TOP + 2 * (CELLH + 12) + FOOT
    img = Image.new("RGB", (width, height), (255, 255, 255))
    d = ImageDraw.Draw(img)
    d.text((18, 14), f"E1 Baseline — {TASK_SHORT[task]}", font=FONT(26, True), fill=DARK)
    d.text((18, 52), "Alle Zellen geprüft von experiments/validate.py; gleiche Kamera je Aufgabe (Referenz-Bounding-Box), "
                     "daher sind Maß-/Lagefehler sichtbar.", font=FONT(14), fill=(80, 80, 80))
    # legend
    lx = 18
    for label, col in [("functional_ok", GREEN), ("spec_ok (nicht druckbar)", AMBER),
                       ("build_ok, spec ✗", ORANGE), ("kein/ungültiges STL", RED)]:
        d.rectangle((lx, 84, lx + 16, 100), fill=col)
        d.text((lx + 22, 84), label, font=FONT(14), fill=DARK)
        lx += 30 + d.textlength(label, font=FONT(14)) + 20

    bounds = ref_bounds(task)
    for j, tool in enumerate(TOOLS):
        cx = LM + j * COLW
        d.text((cx + W / 2 - d.textlength(TOOL_SHORT[tool], font=FONT(17, True)) / 2, TOP - 30),
               TOOL_SHORT[tool], font=FONT(17, True), fill=DARK)
    counts = {}
    for i, model in enumerate(MODELS):
        ry = TOP + i * (CELLH + 12)
        d.text((10, ry + H / 2 - 10), MODEL_SHORT[model].split("-")[0], font=FONT(19, True), fill=DARK)
        d.text((10, ry + H / 2 + 14), model, font=FONT(14), fill=(90, 90, 90))
        nfunc = 0
        for j, tool in enumerate(TOOLS):
            r = e1.get(f"E1_{task}_{tool}_{model}_r1")
            cx = LM + j * COLW
            if not r:
                img.paste(placeholder((W, H), "kein Lauf"), (cx, ry))
                continue
            m = metrics_of(r)
            status, col = status_of(m)
            nfunc += int(m["func"])
            if m["stl"] and os.path.exists(m["stl"]):
                try:
                    thumb = render_stl(m["stl"], bounds=bounds, size=(W, H))
                except Exception as e:
                    thumb = placeholder((W, H), f"Render-Fehler: {type(e).__name__}")
            else:
                thumb = placeholder((W, H), "kein STL")
            cell = tile(thumb, status, metric_lines(m), W, CELLH, W, H)
            img.paste(cell, (cx, ry))
            d.rectangle((cx, ry, cx + W - 1, ry + H - 1), outline=col, width=3)
        counts[model] = nfunc
    y = height - FOOT + 12
    d.text((18, y),
           f"functional_ok: GLM {counts['glm']}/7 · DeepSeek {counts['deepseek']}/7. "
           "Bewertung deterministisch: Bbox ±1,5 mm, Volumen ±10 %, alle Probes, wasserdicht, 1 Körper, "
           "Overhang ≤30 %, Wanddicke ≥1 mm.", font=FONT(14), fill=(60, 60, 60))
    d.text((18, y + 24),
           "Gleiche Kamera auf Referenz-Bbox zentriert: abweichende Größe/Lage/Orientierung ist direkt sichtbar. "
           "Farbrahmen = Status (nicht Modellqualität im ästhetischen Sinn).", font=FONT(13), fill=(110, 110, 110))
    out = os.path.join(FIGDIR, f"fig_e1_{task}.png")
    img.save(out, optimize=True)
    print("wrote", out, img.size)


def fig_e2(rows, e2):
    imp = []
    for b, r in sorted(e2.items()):
        it0 = r["iterations"][0]
        init = bool((it0.get("val_short") or {}).get("functional_ok"))
        fin = bool((r.get("final_val") or {}).get("functional_ok"))
        if not init and fin:
            imp.append((b, r, it0))
    W, H = 360, 270
    title_txt = "E2 Deterministischer Reparatur-Loop — verbesserte Zellen (initial → final)"
    sub_txt = ("5 von 42 Zellen von functional_ok=False auf True verbessert; exakter McNemar p = 0,0625 "
               "(nicht signifikant auf α=0,05). Feedback rein deterministisch (Compiler-/Metrik-Log), kein LLM-Reviewer.")
    foot_txt = ("Wertung: Reparatur hilft in 5 Fällen, kostet bis zu 4 Versuche/21k Tokens und kann Regressionen erzeugen "
                "(5 GLM-Zellen baubar→syntax, nicht gezeigt); kein Signifikanznachweis.")
    _m = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    grid_w = 180 + 2 * (W + 20) + 20
    width = int(max(grid_w, _m.textlength(title_txt, font=FONT(23, True)),
                    _m.textlength(sub_txt, font=FONT(14)), _m.textlength(foot_txt, font=FONT(13)))) + 40
    height = 132 + len(imp) * (H + 76) + 50
    img = Image.new("RGB", (width, height), (255, 255, 255))
    d = ImageDraw.Draw(img)
    d.text((18, 14), title_txt, font=FONT(23, True), fill=DARK)
    d.text((18, 50), sub_txt, font=FONT(14), fill=(60, 60, 60))
    d.text((180 + 20 + W / 2 - 60, 88), "Initial (Versuch 0)", font=FONT(18, True), fill=RED)
    d.text((180 + 2 * (W + 20) - 60, 88), "Final nach Reparatur", font=FONT(18, True), fill=GREEN)
    y = 120
    for b, r, it0 in imp:
        task = r["task"]
        bounds = ref_bounds(task)
        parts = b.replace("E2_", "").replace("_r1", "").split("_")
        tkey, tool_id, model_id = parts[0], parts[-2], parts[-1]
        task_label = {"T1": "T1 Rohrhalter", "T2": "T2 Gehäuse", "T3": "T3 Öffner"}.get(tkey, tkey)
        d.text((10, y + H / 2 - 34), task_label, font=FONT(16, True), fill=DARK)
        d.text((10, y + H / 2 - 10), TOOL_SHORT.get(tool_id, tool_id), font=FONT(14), fill=(60, 60, 60))
        d.text((10, y + H / 2 + 10), MODEL_SHORT.get(model_id, model_id), font=FONT(13), fill=(90, 90, 90))
        init_stl = os.path.join(r["run_dir"], "attempt_0", "out.stl")
        fin_stl = (r.get("final_val") or {}).get("stl_path")
        for k, (stl, err, attempts) in enumerate([
                (init_stl, it0.get("error_class"), 1),
                (fin_stl, r.get("final_error_class"), r.get("n_attempts"))]):
            x = 180 + k * (W + 20)
            if stl and os.path.exists(stl):
                try:
                    thumb = render_stl(stl, bounds=bounds, size=(W, H))
                except Exception:
                    thumb = placeholder((W, H), "Render-Fehler")
            else:
                thumb = placeholder((W, H), "kein STL")
            img.paste(thumb, (x, y))
            col = RED if k == 0 else GREEN
            d.rectangle((x, y, x + W - 1, y + H - 1), outline=col, width=3)
            d.text((x + 4, y + H + 6), f"Fehlerklasse: {err} · Versuche: {attempts}", font=FONT(13),
                   fill=DARK)
        d.text((180 + W + 12, y + H / 2), "→", font=FONT(34, True), fill=DARK)
        y += H + 76
    d.text((18, height - 38), foot_txt, font=FONT(13), fill=(80, 80, 80))
    out = os.path.join(FIGDIR, "fig_e2_repair.png")
    img.save(out, optimize=True)
    print("wrote", out, img.size)


def fig_e9(rows):
    e9 = [r for r in rows if r.get("experiment") == "E9"]
    # judge averages per artifact
    jd = json.load(open(os.path.join(RES, "e9_open_brief.json")))
    jscores = defaultdict(list)
    for j in jd.get("judges", []):
        sc = (j.get("parsed") or {}).get("scores") or {}
        if sc:
            jscores[j["artifact"]].append(sum(sc.values()) / len(sc))
    W, H = 380, 285
    title_txt = "E9 Offener Brief — Freiform-Designs (explorativ, n=4)"
    sub_txt = ("Aufgabe ohne feste Maße; deterministische Prüfung + blinder LLM-Judge (5 Kriterien). "
               "Doku-Score 8/8 in allen 4 Paketen, aber nur 2/4 druckbar.")
    foot_txt = ("Bewertung: Deterministik schlägt Doku-Score — 4× OSH-Doku 8/8, aber nur 2/4 druckbar; "
                "Judge-Scores sind nicht unabhängig (LLM bewertet LLM) und mit objektiver Qualität konfundiert.")
    _m = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    grid_w = 150 + 2 * (W + 14) + 14
    width = int(max(grid_w, _m.textlength(title_txt, font=FONT(24, True)),
                    _m.textlength(sub_txt, font=FONT(14)), _m.textlength(foot_txt, font=FONT(13)))) + 40
    height = 132 + 2 * (H + 84) + 56
    img = Image.new("RGB", (width, height), (255, 255, 255))
    d = ImageDraw.Draw(img)
    d.text((18, 14), title_txt, font=FONT(24, True), fill=DARK)
    d.text((18, 50), sub_txt, font=FONT(14), fill=(60, 60, 60))
    d.text((150, 86), "OpenSCAD", font=FONT(18, True), fill=DARK)
    d.text((150 + (W + 14), 86), "CadQuery", font=FONT(18, True), fill=DARK)
    y = 120
    for model in MODELS:
        d.text((10, y + H / 2 - 14), MODEL_SHORT[model].split("-")[0], font=FONT(18, True), fill=DARK)
        d.text((10, y + H / 2 + 10), model, font=FONT(14), fill=(90, 90, 90))
        for j, tool in enumerate(("openscad", "cadquery")):
            r = next((x for x in e9 if x["model"] == model and x["tool"] == tool), None)
            x = 150 + j * (W + 14)
            if not r:
                continue
            m = metrics_of(r)
            m["func"] = bool(m["printable"])  # E9 has no spec_ok; printable is the deterministic criterion
            stl = m["stl"]
            if stl and os.path.exists(stl):
                try:
                    thumb = render_stl(stl, bounds=None, size=(W, H))
                except Exception:
                    thumb = placeholder((W, H), "Render-Fehler")
            else:
                thumb = placeholder((W, H), "kein STL")
            img.paste(thumb, (x, y))
            ok = bool(r.get("final_val", {}).get("printable"))
            col = GREEN if ok else RED
            d.rectangle((x, y, x + W - 1, y + H - 1), outline=col, width=3)
            status = "printable ✓" if ok else f"nicht druckbar — {r.get('final_error_class')}"
            d.text((x + 4, y + H + 6), status, font=FONT(14, True), fill=col)
            bbox = (r.get("final_val") or {}).get("bbox_mm") or []
            btxt = " × ".join(f"{v:.0f}" for v in bbox) + " mm" if bbox else "keine Bbox"
            l1 = f"Bbox {btxt}"
            if m["components"] is not None:
                l1 += f" · Körper {m['components']}"
            l2 = f"Overhang {100*(m['overhang'] or 0):.1f}% · Wand {m['thick'] or 0:.2f} mm"
            avg = statistics.mean(jscores.get(r["run_id"], [0])) if jscores.get(r["run_id"]) else None
            l3 = f"Judge (5 Kriterien) Ø {avg:.2f}/5 · OSH-Doku 8/8" if avg is not None else "Judge: n/a · OSH-Doku 8/8"
            d.text((x + 4, y + H + 26), l1, font=FONT(13), fill=DARK)
            d.text((x + 4, y + H + 43), l2, font=FONT(13), fill=DARK)
            d.text((x + 4, y + H + 60), l3, font=FONT(13), fill=DARK)
        y += H + 84
    d.text((18, height - 40), foot_txt, font=FONT(13), fill=(80, 80, 80))
    out = os.path.join(FIGDIR, "fig_e9_open_brief.png")
    img.save(out, optimize=True)
    print("wrote", out, img.size)


def main():
    os.makedirs(FIGDIR, exist_ok=True)
    rows = load_rows()
    e1 = primary_e1(rows)
    e2 = primary_e2(rows)
    for task in TASKS:
        fig_e1_task(task, e1)
    fig_e2(rows, e2)
    fig_e9(rows)


if __name__ == "__main__":
    main()
