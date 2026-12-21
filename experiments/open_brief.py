"""E9 exploratory open brief: 'useful OSH desk part' for 2 models x 2 tools."""
import json, os, sys, datetime, concurrent.futures as cf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import ROOT, TOOLS, MODELS, API, read_role, call, parse_files, write_files, run_tool
from validate import validate_mesh, check_osh_files, load_mesh, thickness_stats
from llm_roles import judge_open, extract_json
import trimesh, math, numpy as np

BRIEF = (
    "OFFENER AUFTRAG (Open Source Hardware): Entwirf ein nützliches, originelles Bauteil für den "
    "Schreibtisch (z. B. Kabelhalter, Handy-/Tablet-Halter, Organizer, Klemmbauteil), das mit einem "
    "FDM-Drucker (0.4 mm Düse, 220x220x250 mm Bauraum, PLA/PETG) ohne Stützen druckbar ist. "
    "Du wählst die Geometrie und Maße selbst; halte das Teil funktional und stabil (Wände >= 2 mm). "
    "Liefere: parametrischen CAD-Code (part.<ext>), README.md (Zweck, Funktion, Druckparameter, "
    "Build-Anleitung mit Tool/Kommando, Autor), LICENSE (SPDX-License-Identifier: CERN-OHL-S-2.0), "
    "BOM.csv (part,qty,material,notes). Antworte im Sentinel-Format."
)
PROMPT_SUFFIX = (
    "\n\n--- BRIEF ---\n" + BRIEF +
    "\n\nAntworte ausschließlich im Sentinel-Format ===FILE: name=== ... ===END FILE===."
)

def open_validate(work, task_id="open"):
    stl = os.path.join(work, "out.stl")
    if not os.path.exists(stl) or os.path.getsize(stl) == 0:
        return {"build_ok": False, "load_ok": False, "watertight": False, "printable": False}
    try:
        m = load_mesh(stl)
    except Exception as e:
        return {"build_ok": True, "load_ok": False, "error": str(e)[:200], "watertight": False, "printable": False}
    ext = [float(x) for x in (m.bounds[1] - m.bounds[0])]
    nz = m.face_normals[:, 2]; cen = m.triangles_center; ar = m.area_faces; zmin = float(m.bounds[0][2])
    mask = (nz < -math.cos(math.radians(45))) & (cen[:, 2] > zmin + 0.25)
    oh = float(ar[mask].sum() / ar.sum()) if ar.sum() > 0 else 1.0
    th = thickness_stats(m, n_samples=200)
    comps = len(m.split(only_watertight=False))
    fits = ext[0] <= 220 and ext[1] <= 220 and ext[2] <= 250
    printable = bool(m.is_watertight and m.is_winding_consistent and comps == 1 and oh <= 0.30 and th.get("p5", 0) >= 1.0 and fits)
    return {"build_ok": True, "load_ok": True, "watertight": bool(m.is_watertight),
            "winding_consistent": bool(m.is_winding_consistent), "components": comps,
            "volume_mm3": float(abs(m.volume)), "bbox_mm": ext, "triangles": int(len(m.faces)),
            "overhang_frac": oh, "min_thickness_mm": th.get("p5", 0.0), "fits_volume": fits,
            "printable": printable, "stl_bytes": os.path.getsize(stl)}


def run_job(task_job):
    task_id, tool_id, model_key = task_job["task_id"], task_job["tool_id"], task_job["model_key"]
    run_id = f"E9_{tool_id}_{model_key}_r1"
    run_dir = os.path.join(ROOT, "experiments", "runs", run_id)
    os.makedirs(run_dir, exist_ok=True)
    files_expect = f"part.{TOOLS[tool_id]['ext']}"
    user = (f"ZIEL-TOOL: {tool_id} ({TOOLS[tool_id]['label']}). Datei: {files_expect} muss beim Ausführen out.stl erzeugen.\n"
            "--- CHEATSHEET (verifiziert) ---\n" + open(os.path.join(ROOT, TOOLS[tool_id]["cheatsheet"])).read() + PROMPT_SUFFIX)
    messages = [{"role": "system", "content": read_role("cad_engineer")}, {"role": "user", "content": user}]
    resp = call(model_key, messages, temperature=API["default_temperature"], max_tokens=API["default_max_tokens"])
    files, meta = parse_files(resp.get("content", "")) if resp.get("ok") else ({}, {})
    with open(os.path.join(run_dir, "prompt.json"), "w") as f:
        json.dump({"messages": messages}, f, ensure_ascii=False, indent=2)
    with open(os.path.join(run_dir, "response_0.txt"), "w") as f:
        f.write(resp.get("content", ""))
    work = os.path.join(run_dir, "attempt_0")
    written = write_files(files, work) if files else []
    run = run_tool(tool_id, work) if files else {"exit_code": None, "out_stl_exists": False, "time_s": 0}
    val = open_validate(work) if run.get("out_stl_exists") else {"build_ok": False, "load_ok": False, "watertight": False, "printable": False}
    val["osh_det"] = check_osh_files(files)
    rec = {"run_id": run_id, "experiment": "E9", "task": "E9_open_brief", "tool": tool_id, "model": model_key,
           "model_id": MODELS[model_key], "run_dir": run_dir, "open_brief": BRIEF,
           "response": resp.get("content", "")[:20000], "files": files, "parse_meta": meta,
           "run": {k: v for k, v in run.items() if k not in ("stdout", "stderr")}, "val": val,
           "usage": resp.get("usage"), "latency_s": resp.get("latency_s"),
           "started": datetime.datetime.now().isoformat(timespec="seconds")}
    return rec


def main():
    jobs = [{"task_id": "E9", "tool_id": t, "model_key": m} for t in ["openscad", "cadquery"] for m in MODELS]
    recs = []
    with cf.ThreadPoolExecutor(max_workers=2) as ex:
        for r in ex.map(run_job, jobs):
            recs.append(r)
            print("E9", r["run_id"], "build", r["val"].get("build_ok"), "print", r["val"].get("printable"),
                  "osh", r["val"].get("osh_det", {}).get("score"), "files", list(r["files"].keys()))
    # blind judging: each artifact judged by both models
    judges = []
    for r in recs:
        for jm in MODELS:
            for rep in range(2):
                j = judge_open(jm, BRIEF, r["files"])
                judges.append({"artifact": r["run_id"], "judge": jm, "repeat": rep,
                               "parsed": j.get("parsed"), "raw": (j.get("response") or {}).get("content", "")[:4000]})
                print("JUDGE", r["run_id"], jm, (j.get("parsed") or {}).get("scores"))
    out = {"runs": recs, "judges": judges,
           "generated": datetime.datetime.now().isoformat(timespec="seconds")}
    with open(os.path.join(ROOT, "experiments", "results", "e9_open_brief.json"), "w") as f:
        json.dump(out, f, indent=2, ensure_ascii=False)
    # append compact records to runs.jsonl for analyze
    for r in recs:
        rr = dict(r)
        rr["final_val"] = dict(r["val"])
        rr["final_run"] = dict(r["run"])
        rr["final_error_class"] = "ok" if r["val"].get("printable") else "open_printability"
        rr["n_attempts"] = 1; rr["tokens_total"] = (r.get("usage") or {}).get("total_tokens", 0)
        rr["build_time_total_s"] = (r.get("run") or {}).get("time_s", 0)
        rr["latency_total_s"] = r.get("latency_s", 0)
        with open(os.path.join(ROOT, "experiments", "results", "runs.jsonl"), "a") as f:
            f.write(json.dumps(rr, ensure_ascii=False) + "\n")
    print("saved e9", len(recs), "runs,", len(judges), "judgements")


if __name__ == "__main__":
    main()
