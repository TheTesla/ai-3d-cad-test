"""Core harness: prompts, model calls, tool execution, validation."""
from __future__ import annotations
import json, os, shutil, subprocess, time, uuid, datetime
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from llm import chat  # noqa
from parse_files import parse_files  # noqa
from validate import validate_mesh, load_task  # noqa
from oom_guard import run_guarded  # noqa

with open(os.path.join(ROOT, "experiments", "tools.json")) as f:
    CFG = json.load(f)
with open(os.path.join(ROOT, "experiments", "tasks.json")) as f:
    TASKS = json.load(f)

MODELS = CFG["models"]
API = CFG["api"]
TOOLS = CFG["tools"]


def read_role(name):
    with open(os.path.join(ROOT, "agents", "roles", f"{name}.md")) as f:
        return f.read()


def read_cheatsheet(tool_id):
    p = os.path.join(ROOT, TOOLS[tool_id]["cheatsheet"])
    with open(p) as f:
        return f.read()


def build_cad_prompt(task_id, tool_id, include_cheatsheet=True, extra_note=""):
    task = TASKS[task_id]
    parts = [f"AUFGABE: {task['title']} ({task_id})\n\n{task['spec']}"]
    parts.append(
        f"\nZIEL-CAD-TOOL: {tool_id} ({TOOLS[tool_id]['label']}).\n"
        f"Datei: part.{TOOLS[tool_id]['ext']} muss beim Ausführen out.stl im aktuellen Verzeichnis erzeugen."
    )
    if task_id == "T3_osch_flaschenoeffner":
        parts.append(
            "ERFORDERLICHE DATEIEN (Sentinel-Format): part." + TOOLS[tool_id]["ext"] + ", README.md, LICENSE, BOM.csv. "
            "README.md muss Zweck, Druckparameter (Material, Schichthöhe, Düse, Füllung, Orientierung), Build-Anleitung "
            "(Tool + Kommando), Lizenz und Autor enthalten. LICENSE muss 'SPDX-License-Identifier: CERN-OHL-S-2.0' nennen. "
            "BOM.csv mit Header part,qty,material,notes und mindestens einer Zeile."
        )
    if include_cheatsheet:
        parts.append("\n--- CHEATSHEET (verifiziert) ---\n" + read_cheatsheet(tool_id))
    if extra_note:
        parts.append("\n--- ZUSATZHINWEIS ---\n" + extra_note)
    parts.append(
        "\nAntworte ausschließlich im Sentinel-Format:\n===FILE: DATEINAME===\n<Inhalt>\n===END FILE===\n"
        "Keine weitere Prosa."
    )
    return "\n".join(parts)


def call(model_key, messages, temperature=None, max_tokens=None):
    model = MODELS[model_key]
    return chat(
        model,
        messages,
        temperature=API["default_temperature"] if temperature is None else temperature,
        max_tokens=API["default_max_tokens"] if max_tokens is None else max_tokens,
        timeout=API["timeout_s"],
    )


def run_tool(tool_id, workdir, timeout=None):
    cfg = TOOLS[tool_id]
    cmd = list(cfg["run"])
    if os.path.exists(os.path.join(ROOT, cmd[0])):
        cmd[0] = os.path.join(ROOT, cmd[0])
    env = os.environ.copy()
    env.update(cfg.get("env", {}))
    timeout = timeout or cfg.get("timeout_s", 180)
    out_file = os.path.join(workdir, "out.stl")
    if os.path.exists(out_file):
        os.remove(out_file)
    rec = run_guarded(
        cmd, cwd=workdir, env=env, timeout_s=timeout,
        max_rss_mb=float(os.environ.get("OOM_GUARD_TOOL_RSS_MB", "3200")),
    )
    rec["cwd"] = workdir
    rec["out_stl_exists"] = os.path.exists(out_file) and os.path.getsize(out_file) > 0
    return rec


def write_files(files, workdir):
    os.makedirs(workdir, exist_ok=True)
    written = []
    for name, content in files.items():
        base = os.path.basename(name)
        if base not in {"part.py", "part.scad", "README.md", "LICENSE", "BOM.csv", "print_settings.md"}:
            continue
        with open(os.path.join(workdir, base), "w") as f:
            f.write(content)
        written.append(base)
    return written


def execute_and_validate(files, tool_id, task_id, workdir, timeout=None):
    written = write_files(files, workdir)
    run = run_tool(tool_id, workdir, timeout=timeout)
    stl = os.path.join(workdir, "out.stl")
    val = validate_mesh(stl, task_id, files=files) if run["out_stl_exists"] else {
        "stl_exists": False, "load_ok": False, "watertight": False, "spec_ok": False,
        "printable": False, "functional_ok": False, "probes_total": len(TASKS[task_id]["probes"]),
        "probes_correct": 0, "probe_acc": 0.0, "probe_ok": False, "failed_probes": [],
        "components": None, "osh_det": None,
    }
    if files is not None and task_id == "T3_osch_flaschenoeffner":
        from validate import check_osh_files
        val["osh_det"] = check_osh_files(files)
    return {"written": written, "run": run, "val": val}


def classify_error(run, val, files):
    if run.get("oom_guard_killed"):
        return "oom_guard"
    if not files or not any(k.startswith("part.") for k in files):
        return "parse"
    if run.get("timed_out"):
        return "timeout"
    if run.get("exit_code") != 0:
        err = (run.get("stderr", "") + run.get("stdout", "")).lower()
        if any(w in err for w in ["syntaxerror", "syntax error", "parse error", "unexpected", "invalid"]):
            return "syntax"
        if any(w in err for w in ["attributeerror", "typeerror", "nameerror", "no attribute", "unknown command", "unknown parameter", "got an unexpected keyword"]):
            return "api"
        return "runtime"
    if not run.get("out_stl_exists"):
        return "no_output"
    if not val.get("load_ok"):
        return "mesh_load"
    if not val.get("watertight"):
        return "mesh_not_watertight"
    if not val.get("spec_ok"):
        if not val.get("bbox_ok"):
            return "spec_bbox"
        if not val.get("volume_ok"):
            return "spec_volume"
        if not val.get("probe_ok"):
            return "spec_probes"
        return "spec_other"
    if not val.get("printable"):
        return "printability"
    return "ok"


def save_record(record, results_name="runs.jsonl"):
    path = os.path.join(ROOT, "experiments", "results", results_name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
    return path


def new_run_id(prefix):
    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"{prefix}_{stamp}_{uuid.uuid4().hex[:6]}"
