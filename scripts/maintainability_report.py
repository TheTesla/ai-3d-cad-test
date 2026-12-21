#!/usr/bin/env python3
"""Maintainability metrics for the project's Python modules (radon + AST + literal audit).

Usage: python scripts/maintainability_report.py [baseline|final]
Writes experiments/results/maintainability_<label>.json and docs/MAINTAINABILITY.md (with
before/after comparison if baseline exists)."""
from __future__ import annotations
import ast, json, os, re, sys
from collections import Counter

from radon.complexity import cc_visit
from radon.metrics import mi_visit

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "experiments"))

NUM_RE = re.compile(r"(?<![\w.])-?\d+(?:\.\d+)?")


def analyze_file(path):
    code = open(path, encoding="utf-8").read()
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return {"error": str(e)}
    lines = code.splitlines()
    blank = sum(1 for l in lines if not l.strip())
    comment = sum(1 for l in lines if l.strip().startswith("#"))
    funcs = [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    classes = [n for n in ast.walk(tree) if isinstance(n, ast.ClassDef)]
    documented = 0
    for f in funcs:
        if f.body and isinstance(f.body[0], ast.Expr) and isinstance(getattr(f.body[0], "value", None), ast.Constant) \
                and isinstance(f.body[0].value.value, str):
            documented += 1
    mod_doc = bool(ast.get_docstring(tree))
    blocks = cc_visit(code)
    ccs = [b.complexity for b in blocks]
    mi = mi_visit(code, True)
    nums = NUM_RE.findall(code)
    cnt = Counter(nums)
    # numbers excluding 0/1/2 and small indices for duplication measure
    interesting = Counter({k: v for k, v in cnt.items() if v >= 2 and len(k) >= 2 or (abs(float(k)) >= 10 if re.fullmatch(r"-?\d+(\.\d+)?", k) else False)})
    dup_excess = sum(v - 1 for v in interesting.values())
    return {
        "path": os.path.relpath(path, ROOT),
        "lines_total": len(lines), "lines_blank": blank, "lines_comment": comment,
        "lines_code": len(lines) - blank - comment,
        "functions": len(funcs), "classes": len(classes),
        "docstring_funcs_pct": round(100.0 * documented / len(funcs), 1) if funcs else 100.0,
        "module_docstring": mod_doc,
        "cc_avg": round(sum(ccs) / len(ccs), 2) if ccs else 0.0,
        "cc_max": max(ccs) if ccs else 0,
        "cc_blocks_gt10": sum(1 for c in ccs if c > 10),
        "mi": round(mi, 1),
        "mi_grade": "A" if mi >= 20 else ("B" if mi >= 10 else "C"),
        "numeric_literals_total": len(nums), "numeric_literals_distinct": len(cnt),
        "numeric_duplication_excess": dup_excess,
    }


def collect():
    files = []
    for sub in ("experiments", "scripts"):
        d = os.path.join(ROOT, sub)
        for f in sorted(os.listdir(d)):
            if f.endswith(".py"):
                files.append(os.path.join(d, f))
    return {os.path.relpath(f, ROOT): analyze_file(f) for f in files}


def main():
    label = sys.argv[1] if len(sys.argv) > 1 else "final"
    res = collect()
    out = os.path.join(ROOT, "experiments", "results", f"maintainability_{label}.json")
    json.dump(res, open(out, "w"), indent=1, ensure_ascii=False)
    print("wrote", out, len(res), "files")
    base_path = os.path.join(ROOT, "experiments", "results", "maintainability_baseline.json")
    base = json.load(open(base_path)) if os.path.exists(base_path) and label != "baseline" else None

    key_files = [k for k in res if k.startswith("experiments/asm_") or os.path.basename(k) in (
        "assembly_engine.py", "render_assembly.py", "e17_tool_assembly.py", "make_hardware_packages.py",
        "slice_analysis.py", "analyze_slice.py")]
    md = ["# Maintainability Evaluation (automatisiert + bewertet)", "",
          "**[EIGENE ERKENNTNIS]** Automatisch erhobene Metriken (`scripts/maintainability_report.py`, "
          "radon 6.0.1 + AST + Literal-Audit) über die Python-Module des Projekts"
          + (f" (Stand: **{label}**)." if True else "."),
          "",
          "## Kennzahlen der E17-/Assembly-Module" + (" (Baseline vs. final)" if base else ""),
          ""]
    heads = ["Datei", "LOC", "Fu", "Doc %", "CC avg", "CC max", "CC>10", "MI", "Grade", "Zahl-Lit.", "Dup.-Überschuss"]
    if base:
        heads += ["Δ LOC", "Δ CC avg", "Δ MI"]
    md.append("| " + " | ".join(heads) + " |")
    md.append("|" + "|".join(["---"] * len(heads)) + "|")
    for k in key_files:
        m = res[k]
        row = [k.replace("experiments/", ""), m["lines_code"], m["functions"], m["docstring_funcs_pct"],
               m["cc_avg"], m["cc_max"], m["cc_blocks_gt10"], m["mi"], m["mi_grade"],
               m["numeric_literals_total"], m["numeric_duplication_excess"]]
        if base and k in base:
            b = base[k]
            row += [f"{m['lines_code'] - b['lines_code']:+d}", f"{m['cc_avg'] - b['cc_avg']:+.2f}", f"{m['mi'] - b['mi']:+.1f}"]
        elif base:
            row += ["neu", "neu", "neu"]
        md.append("| " + " | ".join(str(x) for x in row) + " |")
    # summary
    all_mi = [m["mi"] for m in res.values()]
    low = [(k, m["mi"]) for k, m in res.items() if m["mi"] < 20]
    high_cc = [(k, m["cc_max"]) for k, m in res.items() if m["cc_max"] > 10]
    md += ["", "## Gesamtbild",
           f"- {len(res)} Python-Module erfasst; mittlerer MI = {sum(all_mi)/len(all_mi):.1f}, "
           f"Anteil MI ≥ 20 (Grade A): {100*sum(1 for x in all_mi if x >= 20)/len(all_mi):.1f} %.",
           f"- Module mit MI < 20: {len(low)}" + (f" ({', '.join(f'{k} ({v})' for k, v in low[:6])})" if low else "") + ".",
           f"- Funktionen/Blöcke mit CC > 10: {len(high_cc)}" + (f" (max {max(high_cc, key=lambda x: x[1])[1]} in {max(high_cc, key=lambda x: x[1])[0]})" if high_cc else "") + ".",
           "- `numeric_duplication_excess` zählt mehrfach vorkommende, nicht-triviale Zahlenliterale "
           "(ein Indikator für verstreute statt zentraler Parameter — Haupttreiber für Parameter-Drift in "
           "den Assembly-Quelltextbausteinen).",
           "", "## Bewertung und Maßnahmen", ""]
    md += open(os.path.join(ROOT, "docs", "MAINTAINABILITY_NOTES.md")).read().splitlines() if os.path.exists(
        os.path.join(ROOT, "docs", "MAINTAINABILITY_NOTES.md")) else ["(Notizen folgen)"]
    open(os.path.join(ROOT, "docs", "MAINTAINABILITY.md"), "w").write("\n".join(md) + "\n")
    print("wrote docs/MAINTAINABILITY.md")


if __name__ == "__main__":
    main()
