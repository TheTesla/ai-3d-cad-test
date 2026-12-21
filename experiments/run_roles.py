"""E4: Role pipeline vs single-agent. Spec Engineer -> CAD Engineer -> Build/Validate ->
Printability Reviewer -> max 1 repair -> OSH Auditor (T3)."""
import argparse, concurrent.futures as cf, json, os, sys, threading, time, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import (ROOT, TASKS, TOOLS, MODELS, API, read_role, build_cad_prompt, call,
                     parse_files, execute_and_validate, classify_error, save_record, new_run_id)
from run_experiment import run_attempt, feedback_message, summarize_eval, _lock, RUNS_DIR
from llm_roles import spec_plan, review_printability, audit_osh, metrics_context, extract_json


def run_pipeline(job, max_repair=1):
    run_id, task_id, tool_id, model_key = job["run_id"], job["task_id"], job["tool_id"], job["model_key"]
    run_dir = os.path.join(RUNS_DIR, run_id)
    os.makedirs(run_dir, exist_ok=True)
    temperature = API["default_temperature"]
    rec = {"run_id": run_id, "experiment": "E4", "task": task_id, "tool": tool_id, "model": model_key,
           "model_id": MODELS[model_key], "mode": "role_pipeline", "temperature": temperature,
           "run_dir": run_dir, "started": datetime.datetime.now().isoformat(timespec="seconds"),
           "steps": []}

    # 1) Spec Engineer
    plan = spec_plan(model_key, task_id, tool_id, temperature)
    with open(os.path.join(run_dir, "spec_plan.txt"), "w") as f:
        f.write(plan.get("content", ""))
    rec["spec_plan"] = plan.get("content", "")
    rec["steps"].append({"role": "spec_engineer", "ok": plan.get("ok"), "usage": plan.get("usage"),
                         "latency_s": plan.get("latency_s")})

    # 2) CAD Engineer with plan
    user_text = build_cad_prompt(task_id, tool_id, include_cheatsheet=True)
    user_text += "\n\n--- ENGINEERING-CHECKLISTE (Spec Engineer) ---\n" + plan.get("content", "")
    messages = [{"role": "system", "content": read_role("cad_engineer")},
                {"role": "user", "content": user_text}]
    with open(os.path.join(run_dir, "prompt.json"), "w") as f:
        json.dump({"messages": messages}, f, ensure_ascii=False, indent=2)
    attempts = []
    a = run_attempt(task_id, tool_id, model_key, messages, temperature, API["default_max_tokens"], run_dir, 0)
    attempts.append(a)

    # 3) Reviewer (sees metrics)
    metrics_text = None
    if a.get("val") is not None:
        metrics_text = metrics_context(a["val"], task_id)
    rev = review_printability(model_key, task_id, a.get("files") or {}, metrics_text, temperature)
    rec["review_0"] = rev.get("parsed")
    rec["review_0_raw"] = rev.get("response", {}).get("content", "")[:5000]
    rec["steps"].append({"role": "printability_reviewer", "ok": rev["response"].get("ok"),
                         "usage": rev["response"].get("usage"), "latency_s": rev["response"].get("latency_s"),
                         "verdict": (rev.get("parsed") or {}).get("verdict")})

    # 4) optional repair based on reviewer verdict
    reps = 0
    cur = a
    if max_repair > 0:
        verdict = (rev.get("parsed") or {}).get("verdict", "unknown")
        det_ok = bool((cur.get("val") or {}).get("functional_ok"))
        if verdict != "pass" or not det_ok:
            review_txt = json.dumps(rev.get("parsed") or {}, ensure_ascii=False)
            fb = feedback_message(task_id, tool_id, cur.get("files") or {}, cur.get("run") or {}, cur.get("val") or {}, cur.get("error_class"))
            fb += "\n\nREVIEWER-BEFUND (JSON):\n" + review_txt[:3000]
            new_messages = messages + [
                {"role": "assistant", "content": cur["resp"].get("content", "")},
                {"role": "user", "content": fb},
            ]
            new_messages[0] = {"role": "system", "content": read_role("repair_engineer")}
            a2 = run_attempt(task_id, tool_id, model_key, new_messages, temperature, API["default_max_tokens"], run_dir, 1)
            attempts.append(a2)
            reps = 1
            # second review (informational)
            mt2 = metrics_context(a2.get("val"), task_id) if a2.get("val") is not None else None
            rev2 = review_printability(model_key, task_id, a2.get("files") or {}, mt2, temperature)
            rec["review_1"] = rev2.get("parsed")
            rec["review_1_raw"] = rev2.get("response", {}).get("content", "")[:5000]
            rec["steps"].append({"role": "printability_reviewer", "ok": rev2["response"].get("ok"),
                                 "usage": rev2["response"].get("usage"), "latency_s": rev2["response"].get("latency_s"),
                                 "verdict": (rev2.get("parsed") or {}).get("verdict")})
            cur = a2

    # 5) OSH auditor for T3
    final_files = cur.get("files") or {}
    if task_id == "T3_osch_flaschenoeffner" and final_files:
        aud = audit_osh(model_key, final_files, temperature)
        rec["osh_audit"] = aud.get("parsed")
        rec["osh_audit_raw"] = aud.get("response", {}).get("content", "")[:5000]
        rec["steps"].append({"role": "osh_auditor", "ok": aud["response"].get("ok"),
                             "usage": aud["response"].get("usage"), "latency_s": aud["response"].get("latency_s")})

    last = attempts[-1]
    rec["iterations"] = []
    for i, x in enumerate(attempts):
        r = x.get("resp", {})
        rec["iterations"].append({
            "attempt": i, "ok_api": r.get("ok"), "usage": r.get("usage"), "latency_s": r.get("latency_s"),
            "files": list((x.get("files") or {}).keys()), "error_class": x.get("error_class"),
            "build": {k: v for k, v in (x.get("run") or {}).items() if k in ("exit_code", "time_s", "timed_out", "oom_guard_killed", "peak_rss_mb", "out_stl_exists")},
            "val_short": {k: (x.get("val") or {}).get(k) for k in ("watertight", "components", "bbox_ok", "bbox_err_mm", "volume_err_rel", "volume_ok", "probe_acc", "probes_correct", "probes_total", "overhang_frac", "min_thickness_mm", "printable", "spec_ok", "functional_ok", "osh_det")},
        })
    rec["n_attempts"] = len(attempts)
    rec["repairs_done"] = reps
    # token accounting across all model calls
    usages = []
    for s in rec["steps"]:
        if s.get("usage"):
            usages.append(s["usage"])
    for x in attempts:
        u = (x.get("resp") or {}).get("usage") or {}
        if u:
            usages.append(u)
    rec["tokens_total"] = sum(u.get("total_tokens", 0) for u in usages)
    rec["prompt_tokens_total"] = sum(u.get("prompt_tokens", 0) for u in usages)
    rec["completion_tokens_total"] = sum(u.get("completion_tokens", 0) for u in usages)
    rec["latency_total_s"] = round(sum(s.get("latency_s") or 0 for s in rec["steps"]) + sum((x.get("resp") or {}).get("latency_s", 0) for x in attempts), 2)
    rec["final_error_class"] = last.get("error_class")
    rec["final_files"] = list(last.get("files") or {})
    rec["final_run"] = {k: v for k, v in (last.get("run") or {}).items() if k not in ("stdout", "stderr")}
    rec["final_val"] = last.get("val")
    rec["final_response"] = last["resp"].get("content", "") if last.get("resp") else ""
    rec["finished"] = datetime.datetime.now().isoformat(timespec="seconds")
    with _lock:
        save_record(rec)
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--resume", action="store_true")
    arguments = ap.parse_args()
    tools = ["openscad", "cadquery"]
    jobs = []
    for task_id in TASKS:
        for tool_id in tools:
            for model_key in MODELS:
                jobs.append({"run_id": f"E4_{task_id}_{tool_id}_{model_key}_r1",
                             "task_id": task_id, "tool_id": tool_id, "model_key": model_key})
    done = set()
    p = os.path.join(ROOT, "experiments", "results", "runs.jsonl")
    if arguments.resume and os.path.exists(p):
        for line in open(p):
            try:
                done.add(json.loads(line).get("run_id"))
            except Exception:
                pass
    jobs = [j for j in jobs if j["run_id"] not in done]
    print("E4 jobs", len(jobs))
    def exec_job(j):
        try:
            return run_pipeline(j)
        except Exception as e:
            import traceback
            print("JOB ERROR", j["run_id"], traceback.format_exc()[-1500:])
            return {"run_id": j["run_id"], "error": str(e)}
    with cf.ThreadPoolExecutor(max_workers=arguments.workers) as ex:
        for i, rec in enumerate(ex.map(exec_job, jobs), 1):
            fv = rec.get("final_val") or {}
            print(f"[{i}/{len(jobs)}] {rec.get('run_id')} final={rec.get('final_error_class')} spec={fv.get('spec_ok')} func={fv.get('functional_ok')} tokens={rec.get('tokens_total')}", flush=True)


if __name__ == "__main__":
    main()
