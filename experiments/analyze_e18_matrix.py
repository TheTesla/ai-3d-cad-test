"""Analyze E18: E17-Assembly-Komponenten im 7-Tool-Vergleich -> docs/E18_E17_TOOL_MATRIX.md."""
from __future__ import annotations
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "experiments"))
import e18_e17_tool_matrix as bm

TOOLS = bm.TOOLS
SHORT = bm.cb.TOOL_SHORT
RES = os.path.join(ROOT, "experiments", "results", "e18_e17_matrix.json")
OUT = os.path.join(ROOT, "docs", "E18_E17_TOOL_MATRIX.md")


def score_rows(recs, spec):
    rows = []
    for r in recs:
        v = r["val"]
        build_ok = bool(r["exit_code"] == 0 and v.get("stl_exists") and v.get("load_ok"))
        wt = bool(v.get("watertight"))
        comp = v.get("components", 99)
        probe = v.get("probe_acc", 0.0) or 0.0
        vol = v.get("volume_err_rel")
        bbox = v.get("bbox_err_mm", 99)
        bbox = 99.0 if bbox is None else float(bbox)
        tol = spec["vol_tol"]
        fid = 0.0 if r.get("feature_note") else 1.0
        rows.append({"tool": r["tool"], "build_ok": build_ok, "watertight": wt, "components": comp,
                     "probe_acc": probe, "vol_err": vol, "bbox_err": bbox, "time": r["time_s"],
                     "rss": r["peak_rss_mb"], "loc": r["loc"], "feature_note": r.get("feature_note"),
                     "spec_ok": bool(build_ok and wt and comp == 1 and probe == 1.0 and bbox <= 1.5
                                     and vol is not None and vol <= tol and fid == 1.0)})
    ok = [s for s in rows if s["build_ok"]]
    tmin = min((s["time"] for s in ok if s["time"]), default=None)
    rmin = min((s["rss"] for s in ok if s["rss"]), default=None)
    lmin = min((s["loc"] for s in rows if s["loc"]), default=None)
    for s in rows:
        pts = 0.0
        if s["build_ok"]:
            pts += 10
            pts += 10 * (1.0 if (s["watertight"] and s["components"] == 1) else 0.0)
            pts += 25 * s["probe_acc"]
            pts += 10 * (1.0 if s["bbox_err"] <= 1.0 else max(0.0, 1 - (s["bbox_err"] - 1.0) / 5.0))
            pts += 15 * (1.0 if (s["vol_err"] is not None and s["vol_err"] <= tol)
                         else max(0.0, 1 - ((s["vol_err"] or 1.0) - tol) / (2 * tol)))
            pts += 10 * min(1.0, tmin / s["time"]) if tmin and s["time"] else 0.0
            pts += 5 * min(1.0, rmin / s["rss"]) if rmin and s["rss"] else 0.0
            pts += 5 * min(1.0, lmin / s["loc"]) if lmin and s["loc"] else 0.0
            pts += 10 * (0.0 if s["feature_note"] else 1.0)
        s["points"] = round(pts, 1)
    ranked = sorted(rows, key=lambda x: (-x["points"], x["time"] or 1e9))
    for i, s in enumerate(ranked):
        s["rank"] = i + 1
    return ranked


def main():
    recs = json.load(open(RES))["records"]
    by_part = {}
    for r in recs:
        by_part.setdefault(r["part"], []).append(r)
    all_rows = {}
    md = ["# E18 — Wie erfolgreich bauen die 7 CAD-Tools die E17-Baugruppen-Komponenten?", "",
          "**[EIGENE ERKENNTNIS]** Vier repräsentative, komplexe Bauteile der E17-Baugruppen "
          "(Schraubstock-Grundkörper, schrägverzahntes Evolventenzahnrad z17, Schraubzwingen-Schiene "
          "mit 12 Rastlöchern, CVT-Kegelscheibe) wurden in allen sieben Tools idiomatisch nachgebaut "
          "und gegen die B-Rep-Referenz aus CadQuery geprüft (Wasserdichtheit, 1 Körper, "
          "Punktproben, Volumen, Bounding-Box, Zeit, RAM, Quellzeilen). "
          "Rohdaten: `experiments/results/e18_e17_matrix.json`, Generator: `experiments/e18_e17_tool_matrix.py`.", "",
          "**Bewertung (100 P.):** Build/Export OK 10 · wasserdicht & 1 Körper 10 · Punktproben 25 · "
          "Bbox ≤ 1 mm 10 · Volumen innerhalb Toleranz 15 · Zeit 10 · RAM 5 · LOC 5 · "
          "Funktions-/Feature-Treue 10 (0 bei Abweichung, z. B. Stirnrad statt Schrägzahnrad).", "",
          "## Erfolgsmatrix (Punkte; ✓ = spezifikationskonform, ◐ = gebaut mit Abweichung, ✗ = Fehler)", ""]
    hdr = ["Bauteil"] + [SHORT[t] for t in TOOLS]
    md.append("| " + " | ".join(hdr) + " |")
    md.append("|" + "|".join(["---"] * len(hdr)) + "|")
    verdicts = {}
    for pid, spec in bm.PARTS.items():
        rows = {s["tool"]: s for s in score_rows(by_part[pid], spec)}
        all_rows[pid] = rows
        cells = [spec["short"]]
        for t in TOOLS:
            s = rows[t]
            if s["spec_ok"]:
                cells.append(f"✓ {s['points']:.1f}")
                verdicts[(pid, t)] = "ok"
            elif s["build_ok"]:
                cells.append(f"◐ {s['points']:.1f}")
                verdicts[(pid, t)] = "partial"
            else:
                cells.append("✗ 0")
                verdicts[(pid, t)] = "fail"
        md.append("| " + " | ".join(cells) + " |")
    n_total = len(verdicts)
    n_ok = sum(1 for v in verdicts.values() if v == "ok")
    n_part = sum(1 for v in verdicts.values() if v == "partial")
    n_fail = sum(1 for v in verdicts.values() if v == "fail")
    md += ["", f"**Erfolgsquote:** {n_ok}/{n_total} voll spezifikationskonform, {n_part}/{n_total} eingeschränkt, {n_fail}/{n_total} Fehlschläge.", "",
           "## Detailtabellen je Bauteil", ""]
    for pid, spec in bm.PARTS.items():
        rows = sorted(all_rows[pid].values(), key=lambda x: x["rank"])
        md += [f"### {spec['short']} — {spec['desc']}", "",
               f"Referenz: Volumen {spec['vol']:.1f} mm³, Bbox {spec['bbox']}, Toleranz {100*spec['vol_tol']:.2f} %, {len(spec['probes'])} Punktproben.", "",
               "| # | Tool | Build | wasserdicht | Proben | Vol.err % | Bbox mm | t s | RAM MB | LOC | Punkte | Hinweis |",
               "|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for s in rows:
            volp = "–" if s["vol_err"] is None else f"{100*s['vol_err']:.3f}"
            md.append(f"| {s['rank']} | {SHORT[s['tool']]} | {'✓' if s['build_ok'] else '✗'} | "
                      f"{'✓' if (s['watertight'] and s['components']==1) else '✗'} | {s['probe_acc']*100:.0f}% | {volp} | "
                      f"{s['bbox_err']:.2f} | {s['time']:.2f} | {s['rss']:.0f} | {s['loc']} | **{s['points']:.1f}** | "
                      f"{s['feature_note'] or ''} |")
        md.append("")
    # per tool summary
    md += ["## Zusammenfassung je Werkzeug", "",
           "| Tool | Ø Punkte | voll konform | eingeschränkt | Fehler | Ø Zeit s | Ø LOC |",
           "|---|---|---|---|---|---|---|"]
    tool_summary = {}
    for t in TOOLS:
        rows = [all_rows[pid][t] for pid in bm.PARTS]
        v = [verdicts[(pid, t)] for pid in bm.PARTS]
        avg = sum(r["points"] for r in rows) / len(rows)
        avg_t = sum(r["time"] for r in rows if r["time"]) / max(1, sum(1 for r in rows if r["time"]))
        avg_l = sum(r["loc"] for r in rows) / len(rows)
        tool_summary[t] = {"avg_points": round(avg, 1), "ok": v.count("ok"), "partial": v.count("partial"),
                           "fail": v.count("fail"), "avg_time_s": round(avg_t, 2), "avg_loc": round(avg_l, 1)}
        md.append(f"| {SHORT[t]} | {avg:.1f} | {v.count('ok')} | {v.count('partial')} | {v.count('fail')} | {avg_t:.2f} | {avg_l:.1f} |")
    md += ["", "## Befunde", "",
           "- **Alle 7 Tools bauten alle 4 Bauteile geometrisch erfolgreich** (28/28 Läufe exit 0, wasserdicht, 1 Körper). "
           "27/28 erfüllen die volle Spezifikation (Proben 100 %, Bbox ≤ 1 mm, Volumen in Toleranz).",
           "- **Einzige Einschränkung: SolidCraft beim Schrägzahnrad (◐).** Das native `gear.insert` erzeugt ein "
           "Stirnrad um die Z-Achse (keine Helix-Option, kein Achsparameter); das Bauteil ist damit geometrisch "
           "richtig als Evolventen-Stirnrad, aber nicht als Schrägzahnrad gebaut (Vol.err 1,85 %, Bbox-Abweichung 23,2 mm "
           "durch Achslage; Drehung müsste über eine separate Transformationsoperation erfolgen).",
           "- **OpenSCAD** liefert auch das Schrägzahnrad exakt über `linear_extrude(twist=…)` — brauchte aber die korrekte "
           "Twist-Phasenkompensation (`rotate(-twist/2)`), T 4,5 s, 242 MB RAM. Alle CSG-Bauteile in 1,0–2,4 s.",
           "- **FreeCAD** ist bei CSG-Bauteilen am schnellsten (0,20–0,61 s, 4–80 MB) und liegt beim Zahnrad (3,4 s) im Mittelfeld. "
           "- **xyzcadrs (+fuzzyometry)** stellte den Grundkörper, die Schiene und die Kegelscheibe als implizite Felder in 1,0–1,6 s "
           "und 168–247 MB dar (Vol.err ≤ 0,08 %), und auch das Evolventen-Schrägzahnrad als analytisches Feld in 1,0 s "
           "(Vol.err 0,025 %, Bbox 0,03 mm) — bemerkenswert für einen Feldrenderer, aber nur mit handgeschriebener "
           "Zahnflanken-Gleichung und ohne Baugruppen-/Parametrik-Komfort.",
           "- **CadQuery/build123d** liefern die exakten B-Rep-Referenzen (Vol.err ≤ 0,007 %, Bbox ≤ 0,20 mm), brauchen aber "
           "mit 305–543 MB deutlich mehr RAM; die Laufzeiten liegen bei 1,4–3,0 s.",
           "- **Lehre:** Die in E17 verwendete CadQuery-Geometrie ist in allen 7 Tools nachbaubar; der Unterschied liegt "
           "in der Werkzeugstärke (native Zahnrad-/Feature-Befehle, Speicher, Twist-Tricks) und in der Baugruppen-/Prüf-Ebene "
           "(vgl. docs/ASSEMBLY_TOOLS.md), nicht in der Grundgeometrie.", ""]
    open(OUT, "w").write("\n".join(md))
    json.dump({"tool_summary": tool_summary,
               "verdicts": {f"{p}|{t}": v for (p, t), v in verdicts.items()},
               "parts": {pid: {t: {k: v for k, v in s.items()} for t, s in rows.items()} for pid, rows in all_rows.items()}},
              open(RES.replace("e18_e17_matrix.json", "e18_e17_matrix_summary.json"), "w"), indent=1, ensure_ascii=False)
    print("wrote", OUT)
    for t in TOOLS:
        print(SHORT[t], tool_summary[t])


if __name__ == "__main__":
    main()
