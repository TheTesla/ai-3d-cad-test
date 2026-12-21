"""Analyze E16 ambitious engineering benchmark -> docs/AMBITIOUS_PARTS.md + summary JSON."""
from __future__ import annotations
import json, os, statistics, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "experiments"))
import ambitious_benchmark as ab
import ambitious_benchmark2 as ab2
import ambitious_benchmark3 as ab3
import ambitious_benchmark4 as ab4
import ambitious_benchmark5 as ab5

TOOLS = ab.TOOLS
TOOL_SHORT = ab.cb.TOOL_SHORT
FIGMAP = {"D4_getriebe": "fig_e16_d4_zahnrad.png", "D5_pumpe": "fig_e16_d5_pumpe.png", "D6_filter": "fig_e16_d6_filter.png", "D7_kettenrad": "fig_e16_d7_kettenrad.png",
          "D8_waermetauscher": "fig_e16_d8_waermetauscher.png", "D9_flanschkupplung": "fig_e16_d9_kupplung.png",
          "D10_lagerbock": "fig_e16_d10_lagerbock.png", "D11_evolventenzahnrad": "fig_e16_d11_evolventenrad.png",
          "D12_klemmplatte": "fig_e16_d12_klemmplatte.png"}
RES_FILES = [os.path.join(ROOT, "experiments", "results", f) for f in ("ambitious_benchmark.json", "ambitious_benchmark2.json", "ambitious_benchmark3.json", "ambitious_benchmark4.json", "ambitious_benchmark5.json")]
PARTS_ALL = {**ab.PARTS, **ab2.PARTS, **ab3.PARTS, **ab4.PARTS, **ab5.PARTS}


def summarize(rec, part_spec):
    part, tool = rec["part"], rec["tool"]
    bases, var = rec["base"], rec["variant"]
    v0, v1, vv = bases[0].get("val", {}), bases[1].get("val", {}), var.get("val", {})
    build_ok = all(b.get("exit_code") == 0 and b.get("val", {}).get("stl_exists") for b in bases) \
        and v0.get("load_ok") and v1.get("load_ok")
    times = [b.get("time_s") for b in bases if b.get("exit_code") == 0 and b.get("time_s")]
    rsss = [b.get("peak_rss_mb") for b in bases if b.get("peak_rss_mb")]
    vals = [v0, v1]
    wt = all(v.get("watertight") for v in vals)
    comp = max(v.get("components", 99) for v in vals)
    bbox_err = max(v.get("bbox_err_mm", 99) for v in vals)
    vol_err = max(v.get("volume_err_rel", 99) if v.get("volume_err_rel") is not None else 99 for v in vals)
    probe_acc = min(v.get("probe_acc", 0.0) for v in vals)
    deterministic = len({round(v.get("volume", 0), 3) for v in vals}) == 1
    raw_clean = all(not v.get("sliver_removed") and v.get("repaired_faces", 0) == 0 and v.get("filled_loops", 0) == 0 for v in vals)
    variant_ok = bool(var.get("exit_code") == 0 and vv.get("stl_exists") and vv.get("load_ok")
                      and vv.get("watertight") and vv.get("components") == 1
                      and vv.get("bbox_err_mm", 99) <= 1.5
                      and vv.get("volume_err_rel", 99) is not None and vv.get("volume_err_rel", 99) <= part_spec["vol_tol"])
    variant_builds = bool(var.get("exit_code") == 0 and vv.get("stl_exists") and vv.get("load_ok")
                          and vv.get("watertight") and vv.get("components") == 1)
    spec_ok = bool(build_ok and wt and comp == 1 and bbox_err <= 1.5 and vol_err <= part_spec["vol_tol"] and probe_acc == 1.0)
    return {"part": part, "tool": tool, "build_ok": build_ok, "watertight": wt, "components": comp,
            "bbox_err_mm": bbox_err, "volume_err_rel": vol_err, "probe_acc": probe_acc, "spec_ok": spec_ok,
            "time_median_s": statistics.median(times) if times else None,
            "peak_rss_mb": max(rsss) if rsss else None, "loc": bases[0].get("loc"),
            "deterministic": deterministic, "raw_clean": raw_clean, "variant_ok": variant_ok,
            "variant_builds": variant_builds}


def score(rows, part_spec):
    ok = [s for s in rows if s["build_ok"]]
    t_min = min((s["time_median_s"] for s in ok if s["time_median_s"]), default=None)
    r_min = min((s["peak_rss_mb"] for s in ok if s["peak_rss_mb"]), default=None)
    l_min = min((s["loc"] for s in rows if s["loc"]), default=None)
    tol = part_spec["vol_tol"]
    for s in rows:
        pts = 0.0
        if s["build_ok"]:
            bp = 1.0 if s["bbox_err_mm"] <= 1.5 else max(0.0, 1 - (s["bbox_err_mm"] - 1.5) / 5)
            vp = 1.0 if s["volume_err_rel"] <= tol else max(0.0, 1 - (s["volume_err_rel"] - tol) / (2 * tol))
            pts += 20 * s["probe_acc"] + 10 * bp + 10 * vp
            pts += 15 * min(1.0, t_min / s["time_median_s"]) if t_min and s["time_median_s"] else 0
            pts += 10 * min(1.0, r_min / s["peak_rss_mb"]) if r_min and s["peak_rss_mb"] else 0
            pts += 15 if s["variant_ok"] else (7 if s["variant_builds"] else 0)
            pts += 10 * min(1.0, l_min / s["loc"]) if l_min and s["loc"] else 0
            pts += (4 if (s["watertight"] and s["components"] == 1) else 0) + (3 if s["deterministic"] else 0) + (3 if s["raw_clean"] else 0)
        s["points"] = round(pts, 1)
    ranked = sorted(rows, key=lambda x: (-x["points"], x["time_median_s"] or 1e9))
    for i, s in enumerate(ranked):
        s["rank"] = i + 1
    return ranked


def fmt(x, n=2):
    return "–" if x is None else f"{x:.{n}f}"


def table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join(["---"] * len(headers)) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(c) for c in r) + " |")
    return "\n".join(out)


def main():
    data = []
    for rf in RES_FILES:
        if os.path.exists(rf):
            data += json.load(open(rf))["records"]
    parts_present = [p for p in PARTS_ALL if any(r["part"] == p for r in data)]
    md = ["# E16 Anspruchsvolle Ingenieurbauteile: Tool-Vergleich (alle 7 Tools)\n",
          "**[EIGENE ERKENNTNIS]** Jedes Werkstück wurde von mir in allen sieben Tools "
          "(OpenSCAD, CadQuery, build123d, FreeCAD, SolidCraft, xyzcadrs, xyzcadrs+fuzzyometry) "
          "identisch implementiert, zweimal gebaut und plus parametrischer Variante validiert "
          "(Wasserfestigkeit, 1 Körper, Bbox ±1,5 mm, Volumen ±5 %, Probes, Determinismus, "
          "Varianten-Build); 100-Punkte-Rubrik wie E11 (Genauigkeit 40, Zeit 15, RAM 10, "
          "Parametrik 15, LOC 10, Mesh 10).\n"]
    summary = {"parts": {}}
    for part in parts_present:
        spec = PARTS_ALL[part]
        rows = [summarize(r, spec) for r in data if r["part"] == part]
        ranked = score(rows, spec)
        summary["parts"][part] = ranked
        md.append(f"## {spec['title']}\n")
        if part in FIGMAP:
            md.append(f"![{spec['title']}](../publication/figures/{FIGMAP[part]})\n")
        md.append(f"Geometrie: {spec['desc']}. Bbox {spec['bbox']} mm, Referenzvolumen "
                  f"{spec['vol']:.0f} mm³ (Variante: Bbox {spec['bbox_variant']}, "
                  f"Volumen {spec['vol_variant']:.0f} mm³).\n")
        trs = [[s["rank"], TOOL_SHORT[s["tool"]], "✓" if s["spec_ok"] else "✗", fmt(s["probe_acc"]),
                f"{100*s['volume_err_rel']:.2f}%" if s["volume_err_rel"] is not None and s["volume_err_rel"] < 90 else "–",
                fmt(s["bbox_err_mm"]), fmt(s["time_median_s"]), fmt(s["peak_rss_mb"], 0), s["loc"],
                "✓" if s["variant_ok"] else "✗", f"**{s['points']:.1f}**"] for s in ranked]
        md.append(table(["Rang", "Tool", "spec_ok", "Probe-Acc", "Vol-Fehler", "Bbox mm", "Zeit s",
                         "RSS MB", "LOC", "Variante", "Punkte"], trs))
        md.append("")
        top = ranked[0]
        md.append(f"**[EIGENE ERKENNTNIS]** Sieger: **{TOOL_SHORT[top['tool']]}** "
                  f"({top['points']:.1f} P.), vor {TOOL_SHORT[ranked[1]['tool']]} ({ranked[1]['points']:.1f} P.). "
                  f"Alle Tools: {', '.join(TOOL_SHORT[s['tool']] for s in ranked)}.\n")
    out_json = os.path.join(ROOT, "experiments", "results", "ambitious_summary.json")
    json.dump(summary, open(out_json, "w"), indent=2, ensure_ascii=False)
    out = os.path.join(ROOT, "docs", "AMBITIOUS_PARTS.md")
    open(out, "w").write("\n".join(md) + "\n")
    print("wrote", out, out_json)
    for p in parts_present:
        print(p, [(TOOL_SHORT[s["tool"]], s["points"], s["spec_ok"]) for s in summary["parts"][p]])


if __name__ == "__main__":
    main()
