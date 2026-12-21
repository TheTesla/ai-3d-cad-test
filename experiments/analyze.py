"""Aggregate all experiment results into tables (docs/RESULTS.md) and summary.json."""
from __future__ import annotations
import json, math, os, sys, collections, statistics
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scipy.stats import binomtest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "experiments", "results")
TOOLS = ["openscad", "cadquery", "build123d", "freecad", "solidcraft", "xyzcadrs", "xyzcadrs_fuzzyometry"]
TOOL_SHORT = {"openscad": "OpenSCAD", "cadquery": "CadQuery", "build123d": "build123d", "freecad": "FreeCAD",
              "solidcraft": "SolidCraft", "xyzcadrs": "xyzcadrs", "xyzcadrs_fuzzyometry": "xyzcadrs+fuzzy"}
MODELS = ["glm", "deepseek"]
TASKS = ["T1_rohrhalter", "T2_gehaeuse", "T3_osch_flaschenoeffner"]
TASK_SHORT = {"T1_rohrhalter": "T1 Rohrhalter", "T2_gehaeuse": "T2 Gehäuse", "T3_osch_flaschenoeffner": "T3 OSHW-Öffner"}


def load_rows():
    p = os.path.join(RES, "runs.jsonl")
    return [json.loads(l) for l in open(p)] if os.path.exists(p) else []


def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, c - h), min(1.0, c + h))


def primary_e1(rows):
    e1 = {r["run_id"]: r for r in rows if r.get("experiment") == "E1"}
    primary = {}
    priority = {}
    for rid, r in e1.items():
        if rid.endswith("_v2"):
            base, pr = rid[:-3], 3
        elif rid.endswith("_b32k"):
            base, pr = rid[:-5], 2
        else:
            base, pr = rid, 1
        if base not in primary or pr > priority.get(base, 0):
            primary[base] = r
            priority[base] = pr
    return primary


def rec_ok(r):
    v = r.get("final_val") or {}
    return {"build": bool((r.get("final_run") or {}).get("exit_code") == 0 and (r.get("final_run") or {}).get("out_stl_exists")),
            "spec": bool(v.get("spec_ok")), "printable": bool(v.get("printable")), "func": bool(v.get("functional_ok"))}


def table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join(["---"] * len(headers)) + "|"]
    for row in rows:
        out.append("| " + " | ".join(str(x) for x in row) + " |")
    return "\n".join(out)


def pct(k, n):
    return f"{k}/{n} ({100*k/n:.0f}%)" if n else "0/0"


def main():
    rows = load_rows()
    e1 = primary_e1(rows)
    # E2: prefer v2 records over original per cell
    e2_all = {r["run_id"]: r for r in rows if r.get("experiment") == "E2"}
    e2 = {}
    e2_pr = {}
    for rid, r in e2_all.items():
        if rid.endswith("_v2"):
            base, pr = rid[:-3], 2
        else:
            base, pr = rid, 1
        if base not in e2 or pr > e2_pr.get(base, 0):
            e2[base] = r
            e2_pr[base] = pr
    e3 = {r["run_id"]: r for r in rows if r.get("experiment") == "E3"}
    e4 = {r["run_id"]: r for r in rows if r.get("experiment") == "E4"}
    e8 = {r["run_id"]: r for r in rows if r.get("experiment") == "E8"}
    summary = {"counts": {"E1_primary": len(e1), "E2": len(e2), "E3": len(e3), "E4": len(e4), "E8": len(e8)}}
    md = []
    md.append("# Ergebnisse (automatisch aus experiments/results/runs.jsonl)\n")
    md.append(f"Datenstand: {len(rows)} Ergebniszeilen; E1-Primärzellen: {len(e1)} (inkl. 5 Token-Budget-Rescues bei DeepSeek).\n")

    # ---------------- E1 ----------------
    md.append("## E1 Baseline (Single-Shot, T=0.2, Cheatsheet)\n")
    md.append("Erfolg hierarchisch: build_ok (Exit 0 + STL), spec_ok (wasserfest, 1 Körper, Bbox ±1.5 mm, Volumen ±10 %, alle Probes), functional_ok (spec_ok + druckbar: Overhang ≤30 %, Wanddicke ≥1 mm, Bauraum).\n")
    tr = []
    for t in TOOLS:
        cells = [r for r in e1.values() if r["tool"] == t]
        if not cells:
            continue
        tr.append([TOOL_SHORT[t], len(cells), sum(rec_ok(r)["build"] for r in cells),
                   sum(rec_ok(r)["spec"] for r in cells), sum(rec_ok(r)["printable"] for r in cells),
                   sum(rec_ok(r)["func"] for r in cells),
                   round(statistics.median([r.get("tokens_total", 0) for r in cells])),
                   round(statistics.median([r.get("build_time_total_s", 0) for r in cells]), 2)])
    md.append(table(["Tool", "n", "build_ok", "spec_ok", "printable", "functional_ok", "median Tokens", "median Build s"], tr))
    md.append("")
    tr = []
    for m in MODELS:
        cells = [r for r in e1.values() if r["model"] == m]
        tr.append([m, len(cells), sum(rec_ok(r)["build"] for r in cells), sum(rec_ok(r)["spec"] for r in cells),
                   sum(rec_ok(r)["func"] for r in cells),
                   round(statistics.median([r.get("tokens_total", 0) for r in cells])),
                   round(statistics.median([r.get("latency_total_s", 0) for r in cells]), 1),
                   round(statistics.median([r.get("build_time_total_s", 0) for r in cells]), 2)])
    md.append(table(["Modell", "n", "build_ok", "spec_ok", "functional_ok", "median Tokens", "median Modell-Latenz s", "median Build s"], tr))
    md.append("")
    # per task/tool/model matrix spec+func
    tr = []
    for t in TASKS:
        for tool in TOOLS:
            row = [TASK_SHORT[t], TOOL_SHORT[tool]]
            for m in MODELS:
                r = e1.get(f"E1_{t}_{tool}_{m}_r1")
                if r:
                    ok = rec_ok(r)
                    row.append(f"{'S' if ok['spec'] else '-'}{'F' if ok['func'] else '-'} ({r.get('final_error_class')})")
                else:
                    row.append("–")
            tr.append(row)
    md.append("Zellmatrix (S = spec_ok, F = functional_ok; Fehlerklasse):\n")
    md.append(table(["Aufgabe", "Tool", "GLM", "DeepSeek"], tr))
    md.append("")
    # error classes
    ec = collections.Counter(r.get("final_error_class") for r in e1.values())
    md.append("Fehlerklassen E1: " + ", ".join(f"{k}={v}" for k, v in ec.most_common()) + "\n")
    trunc = [r for r in rows if r.get("experiment") == "E1" and not r["run_id"].endswith("_b32k") and
             any((it.get("usage") or {}).get("completion_tokens", 0) >= 8192 for it in r.get("iterations", []))]
    md.append(f"Token-Budget-Artefakt: {len(trunc)} DeepSeek-Zellen erreichten im Erstlauf das 8192-Token-Limit vollständig im Reasoning (leerer/abgeschnittener Content). Sie wurden mit 32768 Tokens wiederholt (Run-IDs `*_b32k`); Primäranalyse nutzt die Wiederholung, die Truncation-Rate wird als Befund berichtet.\n")

    # ---------------- E2 ----------------
    md.append("## E2 Deterministischer Reparatur-Loop (max. 3 Runden)\n")
    pairs = []
    for rid, r in sorted(e2.items()):
        base = rid.replace("E2_", "E1_", 1)
        if base.endswith("_v2"):
            base = base[:-3]
        r1 = e1.get(base)
        if not r1:
            continue
        pairs.append((r1, r))
    if pairs:
        ok0 = [rec_ok(a) for a, b in pairs]
        ok1 = [rec_ok(b) for a, b in pairs]
        # paired changes func
        b_only = sum(1 for a, b in zip(ok0, ok1) if not a["func"] and b["func"])
        w_only = sum(1 for a, b in zip(ok0, ok1) if a["func"] and not b["func"])
        p = binomtest(b_only, b_only + w_only, 0.5).pvalue if (b_only + w_only) else 1.0
        md.append(f"n={len(pairs)} Zellen. Initial: spec_ok {pct(sum(x['spec'] for x in ok0), len(ok0))}, functional_ok {pct(sum(x['func'] for x in ok0), len(ok0))}. "
                  f"Nach Loop: spec_ok {pct(sum(x['spec'] for x in ok1), len(ok1))}, functional_ok {pct(sum(x['func'] for x in ok1), len(ok1))}. "
                  f"Verbessert functional_ok: {b_only}, verschlechtert: {w_only}, exakter McNemar p={p:.3g}.\n")
        dist = collections.Counter(b.get("n_attempts", 1) for a, b in pairs)
        md.append("Reparaturrunden-Verteilung (n_attempts inkl. Erstlauf): " + ", ".join(f"{k}×{v}" for k, v in sorted(dist.items())) + "\n")
        tr = []
        for a, b in pairs:
            if rec_ok(a)["func"] and rec_ok(b)["func"]:
                continue
            tr.append([b["run_id"].replace("E2_", ""), a.get("final_error_class"), rec_ok(a)["spec"], rec_ok(a)["func"],
                       b.get("n_attempts"), b.get("final_error_class"), rec_ok(b)["spec"], rec_ok(b)["func"],
                       b.get("tokens_total")])
        md.append("Nicht-funktionale Zellen im Detail:\n")
        md.append(table(["Zelle", "Fehler initial", "spec0", "func0", "Versuche", "Fehler final", "spec1", "func1", "Tokens ges."], tr))
        md.append("")
    else:
        md.append("(noch keine E2-Daten)\n")

    # ---------------- E3 ----------------
    md.append("## E3 Cheatsheet-Ablation (ohne Dokumentation, T1)\n")
    if e3:
        tr = []
        for rid, r in sorted(e3.items()):
            base = rid.replace("E3_nodocs_", "E1_", 1)
            r1 = e1.get(base)
            tr.append([r["tool"], r["model"], rec_ok(r)["build"], rec_ok(r)["spec"], rec_ok(r)["func"],
                       rec_ok(r1)["spec"] if r1 else "–", rec_ok(r1)["func"] if r1 else "–",
                       r.get("final_error_class")])
        md.append(table(["Tool", "Modell", "build ohne Doku", "spec ohne", "func ohne", "spec mit", "func mit", "Fehlerklasse ohne"], tr))
        md.append("")
    else:
        md.append("(noch keine E3-Daten)\n")

    # ---------------- E4 ----------------
    md.append("## E4 Rollen-Pipeline vs. Single-Agent\n")
    if e4:
        tr = []
        for rid, r in sorted(e4.items()):
            base = rid.replace("E4_", "E1_", 1)
            r1 = e1.get(base)
            tr.append([r["task"], TOOL_SHORT.get(r["tool"], r["tool"]), r["model"],
                       rec_ok(r)["spec"], rec_ok(r)["func"], r.get("n_attempts"), r.get("tokens_total"),
                       rec_ok(r1)["spec"] if r1 else "–", rec_ok(r1)["func"] if r1 else "–",
                       (r.get("review_0") or {}).get("verdict"),
                       (r.get("osh_audit") or {}).get("score")])
        md.append(table(["Aufgabe", "Tool", "Modell", "spec", "func", "Versuche", "Tokens", "E1 spec", "E1 func", "Review0", "OSH-Score"], tr))
        md.append("")
    else:
        md.append("(noch keine E4-Daten)\n")

    # ---------------- E5 ----------------
    p5 = os.path.join(RES, "e5_reviewer_audit.json")
    md.append("## E5 Reviewer-Audit (injizierte Defekte)\n")
    if os.path.exists(p5):
        d5 = json.load(open(p5))
        revs = d5["reviews"]
        tr = []
        for m in MODELS:
            for cond in ["code_only", "metrics"]:
                rs = [x for x in revs if x["model"] == m and x["condition"] == cond and x.get("verdict") in ("pass", "fail")]
                tp = sum(1 for x in rs if not x["ground_truth"]["functional_ok"] and x["verdict"] == "fail")
                fn = sum(1 for x in rs if not x["ground_truth"]["functional_ok"] and x["verdict"] != "fail")
                tn = sum(1 for x in rs if x["ground_truth"]["functional_ok"] and x["verdict"] == "pass")
                fp = sum(1 for x in rs if x["ground_truth"]["functional_ok"] and x["verdict"] != "pass")
                tr.append([m, cond, len(rs), tp, fn, tn, fp])
        md.append(table(["Modell", "Bedingung", "n", "TP (Defekt erkannt)", "FN", "TN (sauber pass)", "FP"], tr))
        md.append("")
    else:
        md.append("(noch keine E5-Daten)\n")

    # ---------------- E6 ----------------
    p6 = os.path.join(RES, "e6_self_assessment.json")
    md.append("## E6 Selbstbewertungs-Kalibrierung\n")
    if os.path.exists(p6):
        d6 = json.load(open(p6))
        tr = []
        for m in MODELS:
            for cond in ["code_only", "metrics"]:
                rs = [x for x in d6 if x["evaluator"] == m and x["condition"] == cond and x["prediction"].get("functional_ok") is not None]
                acc = sum(1 for x in rs if bool(x["prediction"]["functional_ok"]) == bool(x["ground_truth"]["functional_ok"]))
                fp = sum(1 for x in rs if x["prediction"]["functional_ok"] and not x["ground_truth"]["functional_ok"])
                neg = sum(1 for x in rs if not x["ground_truth"]["functional_ok"])
                conf = [x["prediction"].get("confidence") for x in rs if isinstance(x["prediction"].get("confidence"), (int, float))]
                tr.append([m, cond, len(rs), f"{acc}/{len(rs)}", f"{fp}/{neg}" if neg else "–", round(statistics.mean(conf), 1) if conf else "–"])
        md.append(table(["Evaluator", "Bedingung", "n", "functional_ok korrekt", "False Positives auf Fehlschlägen", "mittl. Konfidenz"], tr))
        md.append("")
    else:
        md.append("(noch keine E6-Daten)\n")

    # ---------------- E7 ----------------
    p7 = os.path.join(RES, "microbench.json")
    md.append("## E7 Tool-Mikrobenchmark (Referenzgeometrie 20×10×5 mit Loch d=3)\n")
    if os.path.exists(p7):
        d7 = json.load(open(p7))
        tr = []
        for x in d7:
            tr.append([x["tool"], x["loc"], x["time_median_s"], x["time_min_s"], x["time_max_s"],
                       all(r.get("watertight") for r in x["runs"]), x["runs"][0].get("triangles"),
                       round(x["runs"][0].get("volume_err_rel", -1) * 100, 3),
                       x["deterministic_volume"], x["variant_ok"], round(max(r.get("peak_rss_mb", 0) for r in x["runs"]), 0)])
        md.append(table(["Tool", "LOC", "Median s", "Min s", "Max s", "watertight (3/3)", "Dreiecke", "Volumenfehler %", "determinist. Volumen", "L=30 Variante ok", "Peak RSS MB"], tr))
        md.append("")
    else:
        md.append("(noch keine E7-Daten)\n")

    # ---------------- E8 ----------------
    md.append("## E8 Reproduzierbarkeit / Temperatur (T1, je 3 Repeats)\n")
    if e8:
        tr = []
        for tag, temp in [("t02", 0.2), ("t08", 0.8)]:
            for tool in ["openscad", "cadquery"]:
                for m in MODELS:
                    cells = [r for r in e8.values() if r["run_id"].startswith(f"E8_{tag}_{tool}_{m}_")]
                    if cells:
                        tr.append([temp, TOOL_SHORT[tool], m, len(cells),
                                   sum(rec_ok(r)["spec"] for r in cells), sum(rec_ok(r)["func"] for r in cells),
                                   [round((r.get("final_val") or {}).get("probe_acc", 0) or 0, 2) for r in cells],
                                   sum(rec_ok(r)["func"] for r in cells) / len(cells)])
        md.append(table(["Temp", "Tool", "Modell", "n", "spec_ok", "functional_ok", "probe_acc je Repeat", "Erfolgsquote"], tr))
        md.append("")
    else:
        md.append("(noch keine E8-Daten)\n")

    # ---------------- E9 ----------------
    p9 = os.path.join(RES, "e9_open_brief.json")
    md.append("## E9 Offener Brief (explorativ)\n")
    if os.path.exists(p9):
        d9 = json.load(open(p9))
        tr = []
        for r in d9["runs"]:
            v = r.get("val") or {}
            js = [j for j in d9.get("judges", []) if j.get("artifact") == r["run_id"] and j.get("parsed") and j["parsed"].get("scores")]
            dims = ["function", "printability", "spec_fidelity", "osh_package", "originality"]
            avg = [round(statistics.mean([j["parsed"]["scores"].get(k, 0) for j in js]), 2) for k in dims] if js else []
            tr.append([r["tool"], r["model"], v.get("build_ok"), v.get("watertight"), v.get("components"),
                       v.get("printable"), [round(x, 1) for x in v.get("bbox_mm", [])],
                       round(v.get("overhang_frac", 0) or 0, 3), round(v.get("min_thickness_mm", 0) or 0, 2),
                       (v.get("osh_det") or {}).get("score"), avg])
        md.append(table(["Tool", "Modell", "build", "watertight", "Komp.", "printable", "Bbox mm", "Overhang", "Wanddicke p5", "OSH", "Judge avg [func, print, spec, osh, orig]"], tr))
        md.append("")
    else:
        md.append("(noch keine E9-Daten)\n")

    # ---------------- OSH scores E1 T3 ----------------
    md.append("## OSHW-Doku-Score T3 (deterministisch, 0–8) in E1\n")
    tr = []
    for m in MODELS:
        for tool in TOOLS:
            r = e1.get(f"E1_T3_osch_flaschenoeffner_{tool}_{m}_r1")
            if not r:
                continue
            od = (r.get("final_val") or {}).get("osh_det") or {}
            tr.append([m, TOOL_SHORT[tool], od.get("score"), rec_ok(r)["spec"], r.get("final_error_class")])
    md.append(table(["Modell", "Tool", "OSH-Score", "spec_ok", "Fehlerklasse"], tr))
    md.append("")

    md.append("## Gesamt-Übersicht\n")
    if e1:
        md.append(f"E1 gesamt: spec_ok {pct(sum(rec_ok(r)['spec'] for r in e1.values()), len(e1))}, "
                  f"functional_ok {pct(sum(rec_ok(r)['func'] for r in e1.values()), len(e1))}.\n")
    if e2:
        md.append(f"E2 final: spec_ok {pct(sum(rec_ok(r)['spec'] for r in e2.values()), len(e2))}, "
                  f"functional_ok {pct(sum(rec_ok(r)['func'] for r in e2.values()), len(e2))}.\n")

    open(os.path.join(ROOT, "docs", "RESULTS.md"), "w").write("\n".join(md) + "\n")
    with open(os.path.join(RES, "summary.json"), "w") as f:
        json.dump(summary, f, indent=2)
    print("\n".join(md[-25:]))
    print("wrote docs/RESULTS.md")


if __name__ == "__main__":
    main()
