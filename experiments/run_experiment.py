"""Experiment runner: E1 baseline, E2 repair loop, E3 docs ablation, E8 repeats/temperature."""
from __future__ import annotations
import argparse, concurrent.futures as cf, json, os, shutil, sys, threading, time, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import (ROOT, TASKS, TOOLS, MODELS, API, read_role, read_cheatsheet,
                     build_cad_prompt, call, parse_files, execute_and_validate,
                     classify_error, save_record)
from validate import check_osh_files

RESULT_FILE = os.path.join(ROOT, "experiments", "results", "runs.jsonl")
RUNS_DIR = os.path.join(ROOT, "experiments", "runs")
_lock = threading.Lock()


def task_meta(task_id):
    t = TASKS[task_id]
    return t


def make_messages(role_name, user_text):
    return [
        {"role": "system", "content": read_role(role_name)},
        {"role": "user", "content": user_text},
    ]


def summarize_eval(task_id, files, run, val, err_class):
    """Structured feedback for repair / logging."""
    lines = []
    lines.append(f"Build: {'OK' if run.get('exit_code') == 0 and run.get('out_stl_exists') else 'FEHLGESCHLAGEN'} "
                 f"(exit={run.get('exit_code')}, timeout={run.get('timed_out')}, oom_guard={run.get('oom_guard_killed')})")
    if run.get("exit_code") != 0 or not run.get("out_stl_exists"):
        err = (run.get("stderr") or "")[-1200:]
        out = (run.get("stdout") or "")[-600:]
        if err.strip():
            lines.append("STDERR (Ende):\n" + err)
        if out.strip():
            lines.append("STDOUT (Ende):\n" + out)
        lines.append(f"Fehlerklasse: {err_class}")
        return "\n".join(lines)
    lines.append(f"Fehlerklasse: {err_class}")
    lines.append(f"Wasserfest/geschlossen: {val.get('watertight')} (winding={val.get('winding_consistent')}), "
                 f"Komponenten: {val.get('components')}, Dreiecke: {val.get('triangles')}")
    lines.append(f"Bounding-Box IST: {val.get('bbox_mm')} mm, SOLL: {TASKS[task_id]['bbox_ref_mm']} mm, "
                 f"max. Abweichung: {val.get('bbox_err_mm'):.2f} mm (Toleranz {TASKS[task_id]['bbox_tol_mm']} mm)")
    lines.append(f"Volumen IST: {val.get('volume_mm3'):.1f} mm^3, SOLL: {val.get('volume_ref_mm3')} mm^3, "
                 f"rel. Fehler: {100 * val.get('volume_err_rel', 0):.1f}% (Toleranz 10%)")
    lines.append(f"Probes: {val.get('probes_correct')}/{val.get('probes_total')} korrekt")
    if val.get("failed_probes"):
        lines.append("Fehlgeschlagene Probes (Punkt -> erwartet, tatsächlich):")
        for fp in val["failed_probes"]:
            lines.append(f"  {fp['p']} -> {fp['want']}, tatsächlich {fp['got']} ({fp.get('note', '')})")
    lines.append(f"Overhang-Anteil: {100 * (val.get('overhang_frac') or 0):.1f}% (Grenze 30%), "
                 f"Wanddicke p5: {val.get('min_thickness_mm'):.2f} mm (Grenze 1.0 mm), druckbar: {val.get('printable')}")
    lines.append(f"spec_ok={val.get('spec_ok')}, printable={val.get('printable')}, functional_ok={val.get('functional_ok')}")
    if task_id == "T3_osch_flaschenoeffner":
        od = val.get("osh_det") or check_osh_files(files)
        lines.append(f"OSHW-Doku-Score (deterministisch): {od.get('score')}/{od.get('max')} Details: {od.get('items')}")
    return "\n".join(lines)


def feedback_message(task_id, tool_id, files, run, val, err_class):
    sm = summarize_eval(task_id, files, run, val, err_class)
    return (
        "Dein vorheriger Code wurde ausgeführt und deterministisch geprüft. Ergebnis: NICHT BESTANDEN.\n\n"
        + sm +
        "\n\nBitte korrigiere die Datei(en) vollständig gemäß Spezifikation und liefer sie erneut im "
        "Sentinel-Format (===FILE: name=== ... ===END FILE===). Keine Erklärungen. Stelle sicher, dass "
        "die Ausführung out.stl erzeugt."
    )


def run_attempt(task_id, tool_id, model_key, messages, temperature, max_tokens, workdir, attempt_idx, include_validation=True):
    resp = call(model_key, messages, temperature=temperature, max_tokens=max_tokens)
    files, meta = parse_files(resp.get("content", "")) if resp.get("ok") else ({}, {"method": "api_error"})
    attempt_dir = os.path.join(workdir, f"attempt_{attempt_idx}")
    os.makedirs(attempt_dir, exist_ok=True)
    with open(os.path.join(workdir, f"response_{attempt_idx}.txt"), "w") as f:
        f.write(resp.get("content", ""))
    with open(os.path.join(attempt_dir, "response.txt"), "w") as f:
        f.write(resp.get("content", ""))
    res = {"files": {}, "run": None, "val": None, "error_class": "api_error" if not resp.get("ok") else None}
    if resp.get("ok"):
        ex = execute_and_validate(files, tool_id, task_id, attempt_dir)
        res.update({"files": files, "run": ex["run"], "val": ex["val"]})
        res["error_class"] = classify_error(ex["run"], ex["val"], files)
        # save files at attempt level
        for fn, content in files.items():
            with open(os.path.join(attempt_dir, os.path.basename(fn)), "w") as f:
                f.write(content)
        with open(os.path.join(attempt_dir, "build_log.json"), "w") as f:
            json.dump({"run": ex["run"], "val": ex["val"], "error_class": res["error_class"]}, f, ensure_ascii=False, indent=2)
    else:
        res["api_error"] = resp.get("error")
    res["parse_meta"] = meta
    res["resp"] = resp
    return res


def finalize_record(base, attempts, best_attempt=None):
    """Build record from attempts; final = last attempt (or best)."""
    last = attempts[-1]
    rec = dict(base)
    rec["iterations"] = []
    for i, a in enumerate(attempts):
        r = a.get("resp", {})
        rec["iterations"].append({
            "attempt": i,
            "ok_api": r.get("ok"),
            "latency_s": r.get("latency_s"),
            "usage": r.get("usage"),
            "parse_meta": a.get("parse_meta"),
            "files": list((a.get("files") or {}).keys()),
            "build": {k: v for k, v in (a.get("run") or {}).items() if k in
                      ("exit_code", "time_s", "timed_out", "oom_guard_killed", "peak_rss_mb", "out_stl_exists", "guard")},
            "error_class": a.get("error_class"),
            "val_short": {k: (a.get("val") or {}).get(k) for k in
                          ("watertight", "components", "bbox_ok", "bbox_err_mm", "volume_err_rel", "volume_ok",
                           "probe_acc", "probes_correct", "probes_total", "overhang_frac", "min_thickness_mm",
                           "printable", "spec_ok", "functional_ok", "osh_det", "failed_probes")},
        })
    rec["n_attempts"] = len(attempts)
    rec["tokens_total"] = sum((a.get("resp", {}).get("usage") or {}).get("total_tokens", 0) for a in attempts)
    rec["prompt_tokens_total"] = sum((a.get("resp", {}).get("usage") or {}).get("prompt_tokens", 0) for a in attempts)
    rec["completion_tokens_total"] = sum((a.get("resp", {}).get("usage") or {}).get("completion_tokens", 0) for a in attempts)
    rec["latency_total_s"] = round(sum(a.get("resp", {}).get("latency_s", 0) for a in attempts), 2)
    rec["build_time_total_s"] = round(sum((a.get("run") or {}).get("time_s", 0) for a in attempts), 2)
    rec["final_error_class"] = last.get("error_class")
    rec["final_files"] = list((last.get("files") or {}).keys())
    rec["final_run"] = {k: v for k, v in (last.get("run") or {}).items() if k not in ("stdout", "stderr")}
    rec["final_val"] = last.get("val")
    rec["final_response"] = ""
    try:
        with open(os.path.join(base["run_dir"], f"response_{len(attempts)-1}.txt")) as f:
            rec["final_response"] = f.read()
    except Exception:
        pass
    return rec


def run_single_job(run_id, experiment, task_id, tool_id, model_key, repeat=1, temperature=None,
                   include_cheatsheet=True, mode="single", max_repairs=0, extra_note=""):
    temperature = API["default_temperature"] if temperature is None else temperature
    run_dir = os.path.join(RUNS_DIR, run_id)
    os.makedirs(run_dir, exist_ok=True)
    user_text = build_cad_prompt(task_id, tool_id, include_cheatsheet=include_cheatsheet, extra_note=extra_note)
    messages = make_messages("cad_engineer", user_text)
    with open(os.path.join(run_dir, "prompt.json"), "w") as f:
        json.dump({"messages": messages, "task": task_id, "tool": tool_id, "model": model_key,
                   "temperature": temperature, "mode": mode, "experiment": experiment,
                   "include_cheatsheet": include_cheatsheet}, f, ensure_ascii=False, indent=2)
    base = {"run_id": run_id, "experiment": experiment, "task": task_id, "tool": tool_id,
            "model": model_key, "model_id": MODELS[model_key], "repeat": repeat,
            "temperature": temperature, "mode": mode, "run_dir": run_dir,
            "include_cheatsheet": include_cheatsheet,
            "started": datetime.datetime.now().isoformat(timespec="seconds")}
    attempts = []
    a = run_attempt(task_id, tool_id, model_key, messages, temperature, API["default_max_tokens"], run_dir, 0)
    attempts.append(a)
    # repair loop
    for rep in range(max_repairs):
        if not a.get("run") or a.get("error_class") == "api_error":
            # no usable artifact; still ask once with feedback about API failure? skip
            break
        val = a.get("val") or {}
        if val.get("functional_ok"):
            break
        fb = feedback_message(task_id, tool_id, a.get("files") or {}, a.get("run") or {}, val, a.get("error_class"))
        messages = messages + [
            {"role": "assistant", "content": a["resp"].get("content", "")},
            {"role": "user", "content": fb},
        ]
        # switch system prompt to repair_engineer by replacing first message
        messages[0] = {"role": "system", "content": read_role("repair_engineer")}
        a = run_attempt(task_id, tool_id, model_key, messages, temperature, API["default_max_tokens"], run_dir, rep + 1)
        attempts.append(a)
    rec = finalize_record(base, attempts)
    rec["finished"] = datetime.datetime.now().isoformat(timespec="seconds")
    with _lock:
        save_record(rec)
    return rec


def existing_run_ids():
    ids = set()
    if os.path.exists(RESULT_FILE):
        with open(RESULT_FILE) as f:
            for line in f:
                try:
                    ids.add(json.loads(line)["run_id"])
                except Exception:
                    pass
    return ids


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--exp", required=True, choices=["E1", "E2", "E3", "E8"])
    ap.add_argument("--workers", type=int, default=int(os.environ.get("OOM_GUARD_WORKERS", "2")))
    ap.add_argument("--only-task", default=None)
    ap.add_argument("--only-tool", default=None)
    ap.add_argument("--only-model", default=None)
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--max-repairs", type=int, default=3)
    ap.add_argument("--suffix", default="")
    ap.add_argument("--run-ids", default=None, help="comma-separated base run ids to run")
    args = ap.parse_args()

    jobs = []
    if args.exp == "E1":
        for task_id in TASKS:
            for tool_id in TOOLS:
                for model_key in MODELS:
                    jobs.append(dict(experiment="E1", task_id=task_id, tool_id=tool_id, model_key=model_key,
                                     repeat=1, temperature=API["default_temperature"], include_cheatsheet=True,
                                     mode="single", max_repairs=0,
                                     run_id=f"E1_{task_id}_{tool_id}_{model_key}_r1"))
    elif args.exp == "E2":
        # continue from E1 outputs (repair loop); run_id E2_...
        rescued = {
            "E1_T2_gehaeuse_cadquery_deepseek_r1",
            "E1_T2_gehaeuse_xyzcadrs_deepseek_r1",
            "E1_T2_gehaeuse_xyzcadrs_fuzzyometry_deepseek_r1",
            "E1_T3_osch_flaschenoeffner_xyzcadrs_deepseek_r1",
            "E1_T3_osch_flaschenoeffner_xyzcadrs_fuzzyometry_deepseek_r1",
        }
        for task_id in TASKS:
            for tool_id in TOOLS:
                for model_key in MODELS:
                    base = f"E1_{task_id}_{tool_id}_{model_key}_r1"
                    v2_base = base + "_v2"
                    if os.path.exists(os.path.join(RUNS_DIR, v2_base)):
                        e1_base = v2_base
                    else:
                        e1_base = (base + "_b32k") if base in rescued else base
                    jobs.append(dict(experiment="E2", task_id=task_id, tool_id=tool_id, model_key=model_key,
                                     repeat=1, temperature=API["default_temperature"], include_cheatsheet=True,
                                     mode="repair", max_repairs=args.max_repairs,
                                     e1_base_id=e1_base,
                                     run_id=f"E2_{task_id}_{tool_id}_{model_key}_r1"))
    elif args.exp == "E3":
        for tool_id in ["solidcraft", "xyzcadrs_fuzzyometry", "xyzcadrs"]:
            for task_id in ["T1_rohrhalter"]:
                for model_key in MODELS:
                    jobs.append(dict(experiment="E3", task_id=task_id, tool_id=tool_id, model_key=model_key,
                                     repeat=1, temperature=API["default_temperature"], include_cheatsheet=False,
                                     mode="nodocs", max_repairs=0,
                                     run_id=f"E3_nodocs_{task_id}_{tool_id}_{model_key}_r1"))
    elif args.exp == "E8":
        # repeats at T=0.2 and T=0.8 for T1, tools openscad/cadquery
        for temp_tag, temp in [("t02", 0.2), ("t08", 0.8)]:
            for tool_id in ["openscad", "cadquery"]:
                for model_key in MODELS:
                    for r in (1, 2, 3):
                        jobs.append(dict(experiment="E8", task_id="T1_rohrhalter", tool_id=tool_id, model_key=model_key,
                                         repeat=r, temperature=temp, include_cheatsheet=True,
                                         mode="single", max_repairs=0,
                                         run_id=f"E8_{temp_tag}_{tool_id}_{model_key}_r{r}"))

    if args.only_task:
        jobs = [j for j in jobs if j["task_id"] == args.only_task]
    if args.only_tool:
        jobs = [j for j in jobs if j["tool_id"] == args.only_tool]
    if args.only_model:
        jobs = [j for j in jobs if j["model_key"] == args.only_model]
    if args.run_ids:
        wanted = set(args.run_ids.split(","))
        jobs = [j for j in jobs if j["run_id"] in wanted]
    if args.suffix:
        for j in jobs:
            j["run_id"] = j["run_id"] + args.suffix
    if args.exp == "E2":
        # E2 uses E1 initial run as attempt 0: copy E1 dir and run repairs only
        jobs = [j for j in jobs if os.path.exists(os.path.join(RUNS_DIR, j.get("e1_base_id", j["run_id"].replace("E2_", "E1_", 1))))]
    done = existing_run_ids() if args.resume else set()
    jobs = [j for j in jobs if j["run_id"] not in done]
    if args.limit:
        jobs = jobs[:args.limit]
    print(f"experiment={args.exp} jobs={len(jobs)} workers={args.workers} resume={args.resume}")

    def execute(job):
        t0 = time.time()
        try:
            if job["experiment"] == "E2":
                rec = run_e2_job(job, args.max_repairs)
            else:
                rec = run_single_job(**job)
            return rec
        except Exception as e:
            import traceback
            err = traceback.format_exc()
            print("JOB ERROR", job["run_id"], err[-1000:])
            return {"run_id": job["run_id"], "error": str(e), "traceback": err[-2000:], "experiment": job["experiment"]}

    with cf.ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = {ex.submit(execute, j): j for j in jobs}
        for i, fut in enumerate(cf.as_completed(futs), 1):
            rec = fut.result()
            print(f"[{i}/{len(jobs)}] {rec.get('run_id')} final={rec.get('final_error_class')} "
                  f"spec={((rec.get('final_val') or {}).get('spec_ok'))} "
                  f"func={((rec.get('final_val') or {}).get('functional_ok'))} "
                  f"attempts={rec.get('n_attempts')} tokens={rec.get('tokens_total')}", flush=True)


def run_e2_job(job, max_repairs):
    """Continue from matching E1 run (copy its attempt 0 and iterate repair)."""
    run_id = job["run_id"]
    e1_id = job.get("e1_base_id") or run_id.replace("E2_", "E1_", 1)
    e1_dir = os.path.join(RUNS_DIR, e1_id)
    run_dir = os.path.join(RUNS_DIR, run_id)
    os.makedirs(run_dir, exist_ok=True)
    if not os.path.exists(os.path.join(run_dir, "prompt.json")):
        shutil.copytree(e1_dir, run_dir, dirs_exist_ok=True)
    with open(os.path.join(e1_dir, "prompt.json")) as f:
        prompt = json.load(f)
    messages = prompt["messages"]
    # load E1 record
    e1rec = None
    with open(RESULT_FILE) as f:
        for line in f:
            try:
                r = json.loads(line)
                if r.get("run_id") == e1_id:
                    e1rec = r
            except Exception:
                pass
    if e1rec is None:
        raise RuntimeError(f"missing E1 record {e1_id}")
    final_val = e1rec.get("final_val") or {}
    if final_val.get("functional_ok"):
        rec = dict(e1rec)
        rec.update({"run_id": run_id, "experiment": "E2", "mode": "repair", "n_attempts": e1rec.get("n_attempts", 1),
                    "reused_e1": e1_id})
        with _lock:
            save_record(rec)
        return rec
    # rebuild attempt objects from E1 saved attempt dirs (last attempt)
    idx = e1rec.get("n_attempts", 1) - 1
    last_attempt_dir = os.path.join(run_dir, f"attempt_{idx}")
    resp_txt = ""
    with open(os.path.join(run_dir, f"response_{idx}.txt")) as f:
        resp_txt = f.read()
    files, meta = parse_files(resp_txt)
    with open(os.path.join(last_attempt_dir, "build_log.json")) as f:
        bl = json.load(f)
    last = {"files": files, "run": bl.get("run", {}), "val": bl.get("val", {}),
            "error_class": bl.get("error_class"), "parse_meta": meta,
            "resp": {"ok": True, "content": resp_txt, "usage": {}, "latency_s": 0}}
    attempts = []
    # load all previous attempts metadata for record
    for i in range(idx + 1):
        pth = os.path.join(run_dir, f"attempt_{i}", "build_log.json")
        dd = json.load(open(pth)) if os.path.exists(pth) else {}
        rr = {"ok": True, "content": "", "usage": {}, "latency_s": 0, "ok_api": True}
        attempts.append({"files": {}, "run": dd.get("run", {}), "val": dd.get("val", {}),
                         "error_class": dd.get("error_class"), "resp": rr, "parse_meta": {"method": "loaded"}})
    # continue from last
    cur = last
    reps = 0
    for rep in range(max_repairs):
        val = cur.get("val") or {}
        if val.get("functional_ok"):
            break
        if not cur.get("run"):
            break
        fb = feedback_message(job["task_id"], job["tool_id"], cur.get("files") or {}, cur.get("run") or {}, val, cur.get("error_class"))
        new_messages = messages + [
            {"role": "assistant", "content": resp_txt},
            {"role": "user", "content": fb},
        ]
        new_messages[0] = {"role": "system", "content": read_role("repair_engineer")}
        a = run_attempt(job["task_id"], job["tool_id"], job["model_key"], new_messages, job["temperature"],
                        API["default_max_tokens"], run_dir, len(attempts))
        attempts.append(a)
        resp_txt = a["resp"].get("content", "")
        cur = a
        reps += 1
        # persist updated messages for next iteration
        messages = new_messages
    base = {"run_id": run_id, "experiment": "E2", "task": job["task_id"], "tool": job["tool_id"],
            "model": job["model_key"], "model_id": MODELS[job["model_key"]], "repeat": job["repeat"],
            "temperature": job["temperature"], "mode": "repair", "run_dir": run_dir,
            "include_cheatsheet": True, "started": e1rec.get("started"),
            "reused_e1": e1_id, "repairs_done": reps}
    rec = finalize_record(base, attempts)
    rec["finished"] = datetime.datetime.now().isoformat(timespec="seconds")
    with _lock:
        save_record(rec)
    return rec


if __name__ == "__main__":
    main()
