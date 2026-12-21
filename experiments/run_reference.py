"""Run reference implementations and validate tasks/probes (E0/E7)."""
import json, os, shutil, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import ROOT, TOOLS, TASKS, execute_and_validate, classify_error

REF = os.path.join(ROOT, "experiments", "reference")
OUT = os.path.join(ROOT, "experiments", "reference_runs")
results = []
for task_id in sorted(TASKS):
    tdir = os.path.join(REF, task_id)
    if not os.path.isdir(tdir):
        continue
    for tool_id in sorted(os.listdir(tdir)):
        src = os.path.join(tdir, tool_id)
        if not os.path.isdir(src):
            continue
        work = os.path.join(OUT, task_id, tool_id)
        if os.path.exists(work):
            shutil.rmtree(work)
        shutil.copytree(src, work)
        files = {}
        for fn in os.listdir(work):
            with open(os.path.join(work, fn)) as f:
                files[fn] = f.read()
        res = execute_and_validate(files, tool_id, task_id, work)
        ev = res["val"]
        rec = {
            "task": task_id, "tool": tool_id,
            "exit_code": res["run"]["exit_code"], "timed_out": res["run"]["timed_out"],
            "build_time_s": res["run"]["time_s"],
            "error_class": classify_error(res["run"], ev, files),
            "watertight": ev.get("watertight"), "components": ev.get("components"),
            "volume_mm3": ev.get("volume_mm3"), "volume_err_rel": ev.get("volume_err_rel"),
            "bbox_mm": ev.get("bbox_mm"), "bbox_err_mm": ev.get("bbox_err_mm"),
            "probe_acc": ev.get("probe_acc"), "probes_correct": ev.get("probes_correct"),
            "probes_total": ev.get("probes_total"), "failed_probes": ev.get("failed_probes"),
            "overhang_frac": ev.get("overhang_frac"), "min_thickness_mm": ev.get("min_thickness_mm"),
            "printable": ev.get("printable"), "spec_ok": ev.get("spec_ok"),
            "functional_ok": ev.get("functional_ok"),
            "osh_det": ev.get("osh_det"),
            "stderr_tail": res["run"].get("stderr", "")[-400:],
        }
        results.append(rec)
        print(f"{task_id:28s} {tool_id:22s} exit={rec['exit_code']} t={rec['build_time_s']:.2f}s "
              f"wt={rec['watertight']} comp={rec['components']} volerr={rec['volume_err_rel']} "
              f"bboxerr={rec['bbox_err_mm']} probes={rec['probes_correct']}/{rec['probes_total']} "
              f"oh={rec['overhang_frac']} th={rec['min_thickness_mm']} spec={rec['spec_ok']} print={rec['printable']} cls={rec['error_class']}")
        if rec["failed_probes"]:
            print("   failed probes:", rec["failed_probes"][:5])
        if rec["error_class"] not in ("ok",):
            print("   stderr:", rec["stderr_tail"][-300:])

os.makedirs(os.path.join(ROOT, "experiments", "results"), exist_ok=True)
with open(os.path.join(ROOT, "experiments", "results", "reference_results.json"), "w") as f:
    json.dump(results, f, indent=2, ensure_ascii=False)
print("saved", len(results), "reference results")
