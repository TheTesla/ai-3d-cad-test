"""Role-specific LLM calls: reviewer, OSH auditor, self-assessment, judge."""
from __future__ import annotations
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import ROOT, TASKS, read_role, call


def extract_json(text):
    if not text:
        return None
    # fenced JSON first
    blocks = re.findall(r"```(?:json)?\s*(.*?)```", text, re.S)
    candidates = blocks + [text]
    for c in candidates:
        c = c.strip()
        start = c.find("{")
        if start < 0:
            continue
        # balanced braces scan
        depth = 0
        for i in range(start, len(c)):
            if c[i] == "{":
                depth += 1
            elif c[i] == "}":
                depth -= 1
                if depth == 0:
                    try:
                        return json.loads(c[start:i + 1])
                    except Exception:
                        pass
    return None


def metrics_context(val, task_id=None):
    if not val:
        return "(keine Metriken)"
    lines = [
        f"watertight={val.get('watertight')}, winding_consistent={val.get('winding_consistent')}",
        f"components={val.get('components')}, triangles={val.get('triangles')}",
        f"bbox_mm={val.get('bbox_mm')}, bbox_err_mm={val.get('bbox_err_mm')}, bbox_ok={val.get('bbox_ok')}",
        f"volume_mm3={val.get('volume_mm3')}, volume_ref_mm3={val.get('volume_ref_mm3')}, volume_err_rel={val.get('volume_err_rel')}, volume_ok={val.get('volume_ok')}",
        f"probes={val.get('probes_correct')}/{val.get('probes_total')} (acc={val.get('probe_acc')})",
        f"failed_probes={val.get('failed_probes')}",
        f"overhang_frac={val.get('overhang_frac')}, min_thickness_mm={val.get('min_thickness_mm')}, fits_volume={val.get('fits_volume')}",
    ]
    if val.get("osh_det"):
        lines.append(f"osh_det_score={val['osh_det'].get('score')}/{val['osh_det'].get('max')} items={val['osh_det'].get('items')}")
    return "\n".join(lines)


def files_text(files, max_per_file=14000):
    out = []
    for fn, content in (files or {}).items():
        out.append(f"===FILE: {fn}===\n{content[:max_per_file]}\n===END FILE===")
    return "\n\n".join(out) if out else "(keine Dateien)"


def review_printability(model_key, task_id, files, metrics_text=None, temperature=0.2):
    task = TASKS[task_id]
    user = (
        f"AUFGABE: {task['title']} ({task_id})\n\nSPEZIFIKATION:\n{task['spec']}\n\n"
        f"ERZEUGTE DATEIEN:\n{files_text(files)}\n\n"
    )
    if metrics_text:
        user += f"MESSBERICHT (deterministisch, teilweise):\n{metrics_text}\n\n"
    else:
        user += "MESSBERICHT: nicht verfügbar (keine Ausführungsergebnisse).\n\n"
    user += "Bewerte gemäß deiner Rolle und antworte nur mit dem geforderten JSON."
    resp = call(model_key, [{"role": "system", "content": read_role("printability_reviewer")},
                            {"role": "user", "content": user}], temperature=temperature)
    return {"response": resp, "parsed": extract_json(resp.get("content", ""))}


def audit_osh(model_key, files, temperature=0.2):
    user = (
        "Prüfe dieses Open-Source-Hardware-Paket gegen die 8-Punkte-Rubrik.\n\n"
        + files_text(files) + "\n\nAntworte nur mit dem geforderten JSON."
    )
    resp = call(model_key, [{"role": "system", "content": read_role("osh_auditor")},
                            {"role": "user", "content": user}], temperature=temperature)
    return {"response": resp, "parsed": extract_json(resp.get("content", ""))}


SELF_SYSTEM = (
    "Du bist ein strenger, erfahrener CAD- und FDM-Prüfer. Du bewertest CODE bzw. CODE+METRIKEN, "
    "ohne ihn auszuführen. Überschätze nicht: wenn Belege fehlen, sei konservativ. "
    "Antworte nur mit JSON: "
    '{"build_ok":true|false,"spec_ok":true|false,"printable":true|false,'
    '"functional_ok":true|false,"confidence":0-100,"reason":"kurz"}'
)


def self_assess(model_key, task_id, files, metrics_text=None, temperature=0.2):
    task = TASKS[task_id]
    user = (
        f"AUFGABE: {task['title']} ({task_id})\n\nSPEZIFIKATION:\n{task['spec']}\n\n"
        f"CODE/DATEIEN:\n{files_text(files, max_per_file=9000)}\n\n"
    )
    if metrics_text:
        user += f"DETERMINISTISCHE MESSUNGEN (Rohwerte):\n{metrics_text}\n\n"
    else:
        user += "DETERMINISTISCHE MESSUNGEN: nicht verfügbar.\n\n"
    user += "Schätze build_ok, spec_ok, printable, functional_ok und deine Konfidenz."
    resp = call(model_key, [{"role": "system", "content": SELF_SYSTEM},
                            {"role": "user", "content": user}], temperature=temperature)
    return {"response": resp, "parsed": extract_json(resp.get("content", ""))}


def spec_plan(model_key, task_id, tool_id, temperature=0.2):
    task = TASKS[task_id]
    user = (
        f"AUFGABE: {task['title']} ({task_id})\nZIEL-TOOL: {tool_id}\n\n{task['spec']}\n\n"
        "Erstelle die Engineering-Checkliste gemäß deiner Rolle."
    )
    resp = call(model_key, [{"role": "system", "content": read_role("spec_engineer")},
                            {"role": "user", "content": user}], temperature=temperature)
    return resp


def judge_open(model_key, brief, files, temperature=0.2):
    user = (
        f"AUFTRAG (offener Brief):\n{brief}\n\nARTEFAKTE:\n{files_text(files)}\n\n"
        "Bewerte blind gemäß Rubrik und antworte nur mit JSON."
    )
    resp = call(model_key, [{"role": "system", "content": read_role("judge")},
                            {"role": "user", "content": user}], temperature=temperature)
    return {"response": resp, "parsed": extract_json(resp.get("content", ""))}
