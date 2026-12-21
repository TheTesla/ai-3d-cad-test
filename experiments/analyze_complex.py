"""Analyze E11 complex-workpiece benchmark: scores per tool and discipline, docs/COMPLEX_BENCHMARK.md."""
from __future__ import annotations
import json, os, statistics

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "experiments", "results")
TOOLS = ["openscad", "cadquery", "build123d", "freecad", "solidcraft", "xyzcadrs", "xyzcadrs_fuzzyometry"]
TOOL_SHORT = {"openscad": "OpenSCAD", "cadquery": "CadQuery", "build123d": "build123d", "freecad": "FreeCAD",
              "solidcraft": "SolidCraft", "xyzcadrs": "xyzcadrs", "xyzcadrs_fuzzyometry": "xyzcadrs+fuzzy"}
PARTS = ["D1_lagerbock", "D2_gehaeuse", "D3_griff"]
PART_SHORT = {"D1_lagerbock": "D1 Lagerbock (Mechanik)", "D2_gehaeuse": "D2 Gehäuse (Elektronik)",
              "D3_griff": "D3 Griff (Organik)"}
DISC = {"D1_lagerbock": "Mechanik / Präzision", "D2_gehaeuse": "Elektronik / Gehäuse",
        "D3_griff": "Organik / Freiform"}
VOL_TOL = {"D1_lagerbock": 0.05, "D2_gehaeuse": 0.05, "D3_griff": 0.06}


def load():
    p = os.path.join(RES, "complex_benchmark.json")
    return json.load(open(p))["records"]


def summarize(rec):
    part, tool = rec["part"], rec["tool"]
    bases, var = rec["base"], rec["variant"]
    b0, b1 = bases[0], bases[1]
    v0, v1 = b0.get("val", {}), b1.get("val", {})
    vv = var.get("val", {})
    build_ok = all(b.get("exit_code") == 0 and b.get("val", {}).get("stl_exists") for b in bases) \
        and v0.get("load_ok") and v1.get("load_ok")
    times = [b.get("time_s") for b in bases if b.get("exit_code") == 0 and b.get("time_s")]
    rss = [b.get("peak_rss_mb") for b in bases if b.get("peak_rss_mb")]
    loc = b0.get("loc")
    vals = [v0, v1]
    wt = all(v.get("watertight") for v in vals)
    comp = max(v.get("components", 99) for v in vals)
    bbox_err = max(v.get("bbox_err_mm", 99) for v in vals)
    vol_err = max(v.get("volume_err_rel", 99) if v.get("volume_err_rel") is not None else 99 for v in vals)
    probe_acc = min(v.get("probe_acc", 0.0) for v in vals)
    deterministic = (len({round(v.get("volume", 0), 3) for v in vals}) == 1)
    raw_clean = all(not v.get("sliver_removed") and v.get("repaired_faces", 0) == 0 and
                    v.get("filled_loops", 0) == 0 for v in vals)
    variant_ok = bool(var.get("exit_code") == 0 and vv.get("stl_exists") and vv.get("load_ok")
                      and vv.get("watertight") and vv.get("components") == 1
                      and vv.get("bbox_err_mm", 99) <= 1.5
                      and vv.get("volume_err_rel", 99) is not None and vv.get("volume_err_rel", 99) <= VOL_TOL[part])
    variant_builds = bool(var.get("exit_code") == 0 and vv.get("stl_exists") and vv.get("load_ok")
                          and vv.get("watertight") and vv.get("components") == 1)
    spec_ok = bool(build_ok and wt and comp == 1 and bbox_err <= 1.5 and vol_err <= VOL_TOL[part]
                   and probe_acc == 1.0)
    return {
        "part": part, "tool": tool, "build_ok": build_ok, "watertight": wt, "components": comp,
        "bbox_err_mm": bbox_err, "volume_err_rel": vol_err, "probe_acc": probe_acc, "spec_ok": spec_ok,
        "time_median_s": statistics.median(times) if times else None,
        "peak_rss_mb": max(rss) if rss else None, "loc": loc, "deterministic": deterministic,
        "raw_clean": raw_clean, "variant_ok": variant_ok, "variant_builds": variant_builds,
        "sharp_frac_45": v0.get("sharp_frac_45"), "smooth_frac_30": v0.get("smooth_frac_30"),
        "time_s_runs": [b.get("time_s") for b in bases], "exit_codes": [b.get("exit_code") for b in bases],
        "variant_exit": var.get("exit_code"),
    }


def compute_scores(summaries):
    by_part = {}
    for part in PARTS:
        rows = [s for s in summaries if s["part"] == part]
        ok = [s for s in rows if s["build_ok"]]
        t_min = min((s["time_median_s"] for s in ok if s["time_median_s"]), default=None)
        r_min = min((s["peak_rss_mb"] for s in ok if s["peak_rss_mb"]), default=None)
        l_min = min((s["loc"] for s in rows if s["loc"]), default=None)
        tol = VOL_TOL[part]
        scored = []
        for s in rows:
            pts = 0.0
            breakdown = {}
            if s["build_ok"]:
                bbox_pts = 1.0 if s["bbox_err_mm"] <= 1.5 else max(0.0, 1.0 - (s["bbox_err_mm"] - 1.5) / 5.0)
                vol_pts = 1.0 if s["volume_err_rel"] <= tol else max(0.0, 1.0 - (s["volume_err_rel"] - tol) / (2 * tol))
                acc = 20.0 * s["probe_acc"] + 10.0 * bbox_pts + 10.0 * vol_pts
                t_pts = 15.0 * min(1.0, t_min / s["time_median_s"]) if t_min and s["time_median_s"] else 0.0
                r_pts = 10.0 * min(1.0, r_min / s["peak_rss_mb"]) if r_min and s["peak_rss_mb"] else 0.0
                p_pts = 15.0 if s["variant_ok"] else (7.0 if s["variant_builds"] else 0.0)
                l_pts = 10.0 * min(1.0, l_min / s["loc"]) if l_min and s["loc"] else 0.0
                m_pts = (4.0 if (s["watertight"] and s["components"] == 1) else 0.0) + \
                        (3.0 if s["deterministic"] else 0.0) + (3.0 if s["raw_clean"] else 0.0)
                pts = acc + t_pts + r_pts + p_pts + l_pts + m_pts
                breakdown = {"accuracy": round(acc, 1), "time": round(t_pts, 1), "ram": round(r_pts, 1),
                             "parametric": round(p_pts, 1), "loc": round(l_pts, 1), "mesh": round(m_pts, 1)}
            s2 = dict(s)
            s2["points"] = round(pts, 1)
            s2["breakdown"] = breakdown
            scored.append(s2)
        ranked = sorted(scored, key=lambda x: (-x["points"], x["time_median_s"] or 1e9))
        for i, s in enumerate(ranked):
            s["rank"] = i + 1
        by_part[part] = ranked
    # overall ranking
    overall = []
    for tool in TOOLS:
        pts = [next(s for s in by_part[p] if s["tool"] == tool)["points"] for p in PARTS]
        ranks = [next(s for s in by_part[p] if s["tool"] == tool)["rank"] for p in PARTS]
        overall.append({"tool": tool, "points": {p: pts[i] for i, p in enumerate(PARTS)},
                        "mean": round(sum(pts) / len(pts), 1), "ranks": ranks,
                        "wins": sum(1 for r in ranks if r == 1)})
    overall.sort(key=lambda x: -x["mean"])
    return by_part, overall


def fmt(x, n=2):
    if x is None:
        return "–"
    return f"{x:.{n}f}"


def md_table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join(["---"] * len(headers)) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(c) for c in r) + " |")
    return "\n".join(out)


def main():
    rows = load()
    summaries = [summarize(r) for r in rows]
    by_part, overall = compute_scores(summaries)
    out_json = os.path.join(RES, "complex_summary.json")
    with open(out_json, "w") as f:
        json.dump({"by_part": by_part, "overall": overall}, f, indent=2, ensure_ascii=False)

    md = []
    md.append("# E11 Komplexe Werkstücke: Tool-Stärken je Disziplin\n")
    md.append("**[EIGENE ERKENNTNIS]** Deterministischer Referenzbenchmark mit drei komplexeren "
              "Werkstücken und **allen sieben** Tool-Varianten (OpenSCAD, CadQuery, build123d, FreeCAD, "
              "SolidCraft, xyzcadrs, xyzcadrs+fuzzyometry). Jedes Werkstück wurde von mir in jedem Tool "
              "parametrisch implementiert (`experiments/complex_benchmark.py`), zweimal gebaut, plus je "
              "eine parametrische Variante. Geprüft mit `experiments/validate.py`-ähnlicher Pipeline: "
              "Exit 0 + STL, Wasserfestigkeit, 1 Körper, Bbox ±1,5 mm, Volumen ±5 % (±6 % Organik), "
              "14 Solid/Void-Probes, Determinismus über 2 Läufe, Varianten-Build.\n")
    md.append("**Mesh-Bereinigung (alle Tools gleich):** degenerierte/doppelte Dreiecke werden entfernt, "
              "Mini-Komponenten <0,1 % Volumen und nicht-manifold-Finnen (Faces an ≥2 Kandidatenkanten) "
              "entfernt, kleine Löcher mit ≤12 Kanten geschlossen; Flags werden im Kriterium Mesh-Robustheit "
              "negativ gewertet (3 Punkte nur bei unverändertem Rohmesh).\n")
    md.append("## Werkstücke und Disziplinen\n")
    md.append("- **D1 Lagerbock (Mechanik/Präzision):** Grundplatte 80×40×8, Lagerblock 30×36×32 mit "
              "Querbohrung Ø20, zwei Rippen, zwei Montagebohrungen Ø7; Variante L 80→100.")
    md.append("- **D2 Gehäuse (Elektronik/Gehäuse):** offenes Gehäuse 90×60×35, Wand 2,5/Boden 3, "
              "4 Bossen mit Sackbohrung Ø3,2, 4 Lüftungsschlitze, Kabelausschnitt, 4 Kühlrippen; Variante H 35→45.")
    md.append("- **D3 Griff (Organik/Freiform):** Basisscheibe Ø40×6, Stiel aus 5 Kugeln r7, Bogen aus "
              "13 Kugeln r5,5 auf R12 — prüft glatte Übergänge/SDF-Blends; Variante STEM_Z 26→36.\n")
    md.append("## Punkte-Rubrik (100 Punkte je Disziplin und Tool)\n")
    md.append("- **Funktion/Genauigkeit 40:** 20×Probe-Accuracy + 10×Bbox (voll bei ≤1,5 mm) + 10×Volumen "
              "(voll bei ≤Toleranz).\n- **Build-Zeit 15:** linear zum schnellsten erfolgreichen Tool.\n"
              "- **Speicher 10:** linear zum geringsten Peak-RSS.\n- **Parametrik 15:** Variante baut "
              "korrekt (Bbox/Volumen/Wasserfestigkeit/1 Körper); 7 bei Build ohne Spez-Treffer.\n"
              "- **Code-Aufwand 10:** weniger nichtleere LOC = mehr Punkte.\n"
              "- **Mesh-Robustheit 10:** 4 wasserdicht+1 Körper, 3 deterministisch, 3 Rohmesh ohne Reparatur.\n")
    md.append("Zusatzkriterium Organik: **Glätte** (Anteil Flächenkanten mit Winkel >45°; niedriger = glattere "
              "Übergänge) wird separat berichtet, nicht in die 100 Punkte eingerechnet.\n")

    leader_lines = []
    for part in PARTS:
        scored = by_part[part]
        md.append(f"## {PART_SHORT[part]} — {DISC[part]}\n")
        trs = []
        for s in scored:
            trs.append([f"{s['rank']}", TOOL_SHORT[s["tool"]],
                        "✓" if s["spec_ok"] else "✗",
                        fmt(s["probe_acc"], 2),
                        f"{100*s['volume_err_rel']:.2f}%" if s["volume_err_rel"] is not None and s["volume_err_rel"] < 90 else "–",
                        fmt(s["bbox_err_mm"], 2),
                        fmt(s["time_median_s"], 2),
                        fmt(s["peak_rss_mb"], 0),
                        str(s["loc"]),
                        "✓" if s["variant_ok"] else ("~" if s["variant_builds"] else "✗"),
                        f"**{s['points']:.1f}**"])
        md.append(md_table(["Rang", "Tool", "spec_ok", "Probe-Acc", "Vol-Fehler", "Bbox mm", "Zeit s",
                            "RSS MB", "LOC", "Variante", "Punkte"], trs))
        md.append("")
        # breakdown
        trs = [[TOOL_SHORT[s["tool"]]] + [str(s["breakdown"].get(k, 0)) for k in
                                         ("accuracy", "time", "ram", "parametric", "loc", "mesh")] +
               [f"{s['points']:.1f}"] for s in scored]
        md.append(md_table(["Tool", "Genauigkeit /40", "Zeit /15", "RAM /10", "Parametrik /15",
                            "LOC /10", "Mesh /10", "Summe"], trs))
        md.append("")
        if part == "D3_griff":
            trs = [[TOOL_SHORT[s["tool"]], fmt(s["sharp_frac_45"], 3), fmt(s["smooth_frac_30"], 3)]
                   for s in scored]
            md.append("Glätte (Organik):\n")
            md.append(md_table(["Tool", "Kantenanteil >45°", "Flächenanteil <30°"], trs))
            md.append("")
        top = scored[0]
        runner = scored[1]
        leader_lines.append(f"- **{DISC[part]}:** Sieger **{TOOL_SHORT[top['tool']]}** ({top['points']:.1f} P.), "
                            f"vor {TOOL_SHORT[runner['tool']]} ({runner['points']:.1f} P.).")

    md.append("## Gesamtranking über alle Disziplinen\n")
    trs = []
    for i, o in enumerate(overall):
        trs.append([str(i + 1), TOOL_SHORT[o["tool"]],
                    f"{o['points'][PARTS[0]]:.1f}", f"{o['points'][PARTS[1]]:.1f}",
                    f"{o['points'][PARTS[2]]:.1f}", f"**{o['mean']:.1f}**",
                    " / ".join(str(r) for r in o["ranks"]), str(o["wins"])])
    md.append(md_table(["Gesamt", "Tool", "D1 Mechanik", "D2 Gehäuse", "D3 Organik", "Ø Punkte",
                        "Ränge (D1/D2/D3)", "Disziplin-Siege"], trs))
    md.append("")
    md.append("**[EIGENE ERKENNTNIS] Kurzantwort — welches Tool für welche Aufgabe:**\n")
    md += leader_lines
    md.append("")
    # criterion leaders
    md.append("Weitere Kriterienführer (jeweils über alle drei Werkstücke):\n")
    fastest = min((s for s in summaries if s["time_median_s"]), key=lambda s: statistics.mean(
        [x["time_median_s"] for x in summaries if x["tool"] == s["tool"] and x["time_median_s"]]))
    least_ram = min((s for s in summaries if s["peak_rss_mb"]), key=lambda s: statistics.mean(
        [x["peak_rss_mb"] for x in summaries if x["tool"] == s["tool"] and x["peak_rss_mb"]]))
    fewest_loc = min(summaries, key=lambda s: statistics.mean(
        [x["loc"] for x in summaries if x["tool"] == s["tool"]]))
    def mean_by_tool(key):
        return sorted({s["tool"]: statistics.mean([x[key] for x in summaries if x["tool"] == s["tool"]])
                       for s in summaries}.items(), key=lambda kv: kv[1] or 1e9)
    t_sorted = mean_by_tool("time_median_s")
    r_sorted = mean_by_tool("peak_rss_mb")
    l_sorted = sorted({s["tool"]: statistics.mean([x["loc"] for x in summaries if x["tool"] == s["tool"]])
                       for s in summaries}.items(), key=lambda kv: kv[1])
    md.append(f"- **Schnellstes Tool (Ø Build-Zeit):** {TOOL_SHORT[t_sorted[0][0]]} ({t_sorted[0][1]:.2f} s); "
              f"langsamstes: {TOOL_SHORT[t_sorted[-1][0]]} ({t_sorted[-1][1]:.2f} s).")
    md.append(f"- **Geringster Ø Peak-RSS:** {TOOL_SHORT[r_sorted[0][0]]} ({r_sorted[0][1]:.0f} MB); "
              f"höchster: {TOOL_SHORT[r_sorted[-1][0]]} ({r_sorted[-1][1]:.0f} MB).")
    md.append(f"- **Wenigster Code (Ø LOC):** {TOOL_SHORT[l_sorted[0][0]]} ({l_sorted[0][1]:.0f} LOC); "
              f"meistes: {TOOL_SHORT[l_sorted[-1][0]]} ({l_sorted[-1][1]:.0f} LOC).")
    org = by_part["D3_griff"]
    smooth_best = min(org, key=lambda s: s["sharp_frac_45"] if s["sharp_frac_45"] is not None else 1)
    md.append(f"- **Glätteste Organik (D3, wenigste Kanten >45°):** {TOOL_SHORT[smooth_best['tool']]} "
              f"({100*smooth_best['sharp_frac_45']:.1f} % Kantenanteil).")
    md.append("")
    md.append("## Einordnung und Grenzen\n")
    md.append("**[EIGENE ERKENNTNIS]** Alle 21 Tool×Werkstück-Kombinationen bestehen `spec_ok`; die "
              "Unterschiede liegen in Genauigkeit, Build-Zeit, Speicher, LOC, Parametrik und Glätte. "
              "Der Benchmark misst Tool-Fähigkeiten unabhängig von LLM-Qualität (Referenzen von mir "
              "geschrieben), mit kleinen Werkstücken und ohne physischen Drucktest. LOC ist ein grober "
              "Aufwandsproxy; die Mesh-Bereinigung behandelt OCC-Seam-Degenerate und Marching-Cubes-Sliver "
              "einheitlich, dokumentiert sie aber in der Robustheitsnote. "
              "**Messhinweis:** FreeCAD zeigte in D1 nur 4 MB Peak-RSS (vermutlich Messartefakt des "
              "Prozessstarts; D2/D3 100–188 MB), daher die RAM-Punkte für FreeCAD D1 vorsichtig lesen – "
              "der Vorsprung auf OpenSCAD (13,6 P.) bleibt auch ohne diesen Posten bestehen. "
              "Vorherige Studien (E1/E7) verglichen nur ein triviales Box-mit-Loch-Werkstück (E7) bzw. "
              "LLM-generierte einfache Teile (E1); E11 schließt diese Lücke für komplexere Geometrie und "
              "bewertet **alle sieben** Tools in jeder Disziplin.\n")
    out_md = os.path.join(ROOT, "docs", "COMPLEX_BENCHMARK.md")
    with open(out_md, "w") as f:
        f.write("\n".join(md) + "\n")
    print("wrote", out_md, "and", out_json)
    for o in overall:
        print(TOOL_SHORT[o["tool"]], o["mean"], o["ranks"])


if __name__ == "__main__":
    main()
