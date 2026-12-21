"""Analyze E12 (LLMs on complex workpieces in all 7 tools) -> docs/COMPLEX_LLM.md."""
from __future__ import annotations
import json, os, statistics, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "experiments", "results", "complex_llm.jsonl")
TOOLS = ["openscad", "cadquery", "build123d", "freecad", "solidcraft", "xyzcadrs", "xyzcadrs_fuzzyometry"]
TOOL_SHORT = {"openscad": "OpenSCAD", "cadquery": "CadQuery", "build123d": "build123d", "freecad": "FreeCAD",
              "solidcraft": "SolidCraft", "xyzcadrs": "xyzcadrs", "xyzcadrs_fuzzyometry": "xyzcadrs+fuzzy"}
MODELS = ["glm", "deepseek"]
MODEL_SHORT = {"glm": "GLM-5.3-Flash", "deepseek": "DeepSeek-V4.1-Flash"}
PARTS = ["D1_lagerbock", "D2_gehaeuse", "D3_griff"]
PART_TITLE = {"D1_lagerbock": "D1 Lagerbock (Mechanik / Präzision)",
              "D2_gehaeuse": "D2 Elektronik-Gehäuse",
              "D3_griff": "D3 Organischer Griff (Organik / Freiform)"}
PART_SPEC = {
    "D1_lagerbock": "Grundplatte 80×40×8, Lagerblock 30×36×32 mit Querbohrung Ø20, zwei Rippen, zwei Montagebohrungen Ø7",
    "D2_gehaeuse": "offenes Gehäuse 90×60×35, Wand 2,5/Boden 3, 4 Bossen mit Sackbohrung Ø3,2, 4 Lüftungsschlitze, Kabelausschnitt, 4 Kühlrippen",
    "D3_griff": "Basisscheibe Ø40×6, Stiel aus 5 Kugeln r7, Bogen aus 13 Kugeln r5,5 auf R12 (SDF-/Kugel-Blends)",
}


def load():
    out = {}
    for line in open(RES):
        if line.strip():
            r = json.loads(line)
            out[(r["task"], r["tool"], r["model"])] = r
    return out


def table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join(["---"] * len(headers)) + "|"]
    for row in rows:
        out.append("| " + " | ".join(str(x) for x in row) + " |")
    return "\n".join(out)


def main():
    data = load()
    parts = [p for p in PARTS if any(k[0] == p for k in data)]
    summary = {"parts": {}, "overall_models": {}}
    md = []
    md.append("# E12 Sprachmodelle auf komplexen Werkstücken (alle 7 Tools)\n")
    md.append("**[EIGENE ERKENNTNIS]** Brücke zwischen E1 (einfache LLM-Aufgaben) und E11 "
              "(von mir implementierte komplexe Referenzen): Beide Modelle lösten die komplexen "
              "Werkstücke in **allen sieben** Tools je einmal (Single-Shot, T=0,2, max_tokens 32768, "
              "Rollen-Prompt `cad_engineer` + verifiziertes Cheatsheet, kein Repair). Validierung "
              "identisch zu E11: Exit 0 + STL, wasserdicht, 1 Körper, Bbox ±1,5 mm, Volumen ±5 % "
              "(±6 % Organik), 14 Solid/Void-Probes.\n")

    for part in parts:
        recs = {k: r for k, r in data.items() if k[0] == part}
        md.append(f"## {PART_TITLE[part]}\n")
        md.append(f"Aufgabe: {PART_SPEC[part]}. n = {len(recs)} Zellen (7 Tools × 2 Modelle).\n")
        rows = []
        for tool in TOOLS:
            row = [TOOL_SHORT[tool]]
            for model in MODELS:
                r = recs.get((part, tool, model))
                if not r:
                    row.append("–")
                    continue
                v = r.get("final_val") or {}
                pa = v.get("probe_acc")
                ve = v.get("volume_err_rel")
                status = "**ok**" if r.get("spec_ok") else f"✗ {r['final_error_class']}"
                extra = f"{pa:.2f} Probes" if pa is not None else "keine Metriken"
                if ve is not None:
                    extra += f", Vol {100*ve:.1f}%"
                row.append(f"{status} ({extra})")
            rows.append(row)
        md.append(table(["Tool", "GLM-5.3-Flash", "DeepSeek-V4.1-Flash"], rows))
        md.append("")
        part_summary = {"models": {}, "tools": {}, "cells": {}}
        for model in MODELS:
            rs = [r for r in recs.values() if r["model"] == model]
            part_summary["models"][model] = {
                "n": len(rs), "ok": sum(bool(r.get("spec_ok")) for r in rs),
                "median_tokens": statistics.median([r.get("tokens_total") or 0 for r in rs]) if rs else 0,
                "median_latency_s": statistics.median([r.get("latency_total_s") or 0 for r in rs]) if rs else 0,
                "errors": dict(collections.Counter(r["final_error_class"] for r in rs)),
            }
        for tool in TOOLS:
            rs = [r for r in recs.values() if r["tool"] == tool]
            part_summary["tools"][tool] = {
                "n": len(rs), "ok": sum(bool(r.get("spec_ok")) for r in rs),
                "errors": [r["final_error_class"] for r in rs],
            }
        for r in recs.values():
            part_summary["cells"][f"{r['tool']}_{r['model']}"] = {
                "spec_ok": bool(r.get("spec_ok")), "error_class": r["final_error_class"],
                "probe_acc": (r.get("final_val") or {}).get("probe_acc"),
                "volume_err_rel": (r.get("final_val") or {}).get("volume_err_rel"),
                "bbox_err_mm": (r.get("final_val") or {}).get("bbox_err_mm"),
                "tokens_total": r.get("tokens_total"), "latency_s": r.get("latency_total_s"),
            }
        summary["parts"][part] = part_summary
        rows = []
        for model in MODELS:
            s = part_summary["models"][model]
            rows.append([MODEL_SHORT[model], s["n"], f"{s['ok']}/{s['n']}",
                         ", ".join(f"{k}={v}" for k, v in sorted(s["errors"].items(), key=lambda kv: -kv[1])),
                         round(s["median_tokens"]), round(s["median_latency_s"], 1)])
        md.append(table(["Modell", "n", "spec_ok", "Fehlerklassen", "Median Tokens", "Median Latenz s"], rows))
        md.append("")
        rows = []
        for tool in TOOLS:
            s = part_summary["tools"][tool]
            rows.append([TOOL_SHORT[tool], s["n"], f"{s['ok']}/{s['n']}", ", ".join(s["errors"])])
        md.append(table(["Tool", "n", "spec_ok (beide Modelle)", "Fehlerklassen (GLM, DeepSeek)"], rows))
        md.append("")

    md.append("## Gesamt über alle Werkstücke\n")
    rows = []
    for model in MODELS:
        rs = [r for r in data.values() if r["model"] == model]
        s = {"n": len(rs), "ok": sum(bool(r.get("spec_ok")) for r in rs),
             "median_tokens": statistics.median([r.get("tokens_total") or 0 for r in rs]) if rs else 0,
             "median_latency_s": statistics.median([r.get("latency_total_s") or 0 for r in rs]) if rs else 0,
             "errors": dict(collections.Counter(r["final_error_class"] for r in rs))}
        summary["overall_models"][model] = s
        rows.append([MODEL_SHORT[model], s["n"], f"{s['ok']}/{s['n']}",
                     ", ".join(f"{k}={v}" for k, v in sorted(s["errors"].items(), key=lambda kv: -kv[1])),
                     round(s["median_tokens"]), round(s["median_latency_s"], 1)])
    md.append(table(["Modell", "n", "spec_ok", "Fehlerklassen", "Median Tokens", "Median Latenz s"], rows))
    md.append("")
    md.append("## Einordnung\n")
    md.append("**[EIGENE ERKENNTNIS]** In E11 bestehen alle 7 Tools alle drei Referenzwerkstücke "
              "(100 %). In E12 scheitern die LLMs je nach Werkstück und Tool an einem Teil der Zellen: "
              "Die Tool-Wahl ist nicht der einzige Engpass – fehlerfreie Code-Generierung komplexer "
              "Mehrfach-Features bzw. mehrteiliger Kugelketten ist es. Fehlerklassen und Probes "
              "unterscheiden Syntax-/API-Fehler von semantischen Geometriefehlern. Die Zellzahlen "
              "sind klein (n=7 je Modell und Werkstück, je Tool n=2) und erlauben keine "
              "Signifikanzaussagen.\n")
    out = os.path.join(ROOT, "docs", "COMPLEX_LLM.md")
    open(out, "w").write("\n".join(md) + "\n")
    json.dump(summary, open(os.path.join(ROOT, "experiments", "results", "complex_llm_summary.json"), "w"),
              indent=2, ensure_ascii=False)
    print("wrote", out)
    for p, ps in summary["parts"].items():
        print(p, {m: ps["models"][m]["ok"] for m in MODELS}, {t: ps["tools"][t]["errors"] for t in TOOLS})
    print("overall", {m: (summary["overall_models"][m]["ok"], summary["overall_models"][m]["n"]) for m in MODELS})


if __name__ == "__main__":
    main()
