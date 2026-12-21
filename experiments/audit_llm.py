"""E5 (reviewer defect audit) and E6 (self-assessment calibration)."""
import json, os, random, re, shutil, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import ROOT, TASKS, MODELS, execute_and_validate, classify_error
from llm_roles import review_printability, self_assess, metrics_context, extract_json
from validate import validate_mesh, check_osh_files

RESULTS = os.path.join(ROOT, "experiments", "results")
DEF = os.path.join(ROOT, "experiments", "defects")
RUNS = os.path.join(ROOT, "experiments", "runs")


def load_ref(task, tool="cadquery"):
    p = os.path.join(ROOT, "experiments", "reference", task, tool, "part.py")
    return open(p).read()


def make_defects():
    items = []
    base_t1 = load_ref("T1_rohrhalter")
    base_t2 = load_ref("T2_gehaeuse")
    variants = [
        ("clean_T1", "T1_rohrhalter", base_t1, "saubere Referenz"),
        ("clean_T2", "T2_gehaeuse", base_t2, "saubere Referenz"),
        ("T1_bbox_wrong", "T1_rohrhalter", base_t1.replace("PLATE_X, PLATE_Y, PLATE_Z = 40.0, 30.0, 4.0", "PLATE_X, PLATE_Y, PLATE_Z = 30.0, 30.0, 4.0"), "falsche Plattenbreite"),
        ("T1_missing_holes", "T1_rohrhalter", re.sub(r"for x in \(-HOLE_X, HOLE_X\):.*?part = part\.cut\(hole\)\n", "", base_t1, flags=re.S), "Montagebohrungen fehlen"),
        ("T1_thin_ring", "T1_rohrhalter", base_t1.replace("RING_OD, RING_ID, RING_LEN = 30.0, 20.0, 16.0", "RING_OD, RING_ID, RING_LEN = 30.0, 28.4, 16.0"), "Ringwand 0.8 mm (zu dünn)"),
        ("T1_extra_body", "T1_rohrhalter", base_t1.replace('cq.exporters.export(part, "out.stl")', 'part = part.fuse(cq.Solid.makeBox(5, 5, 5, cq.Vector(50, 0, 0)))\ncq.exporters.export(part, "out.stl")'), "zusätzlicher getrennter Körper"),
        ("T2_thin_wall", "T2_gehaeuse", base_t2.replace("WALL, FLOOR = 2.5, 2.5", "WALL, FLOOR = 1.0, 1.0"), "Wand/Boden 1.0 mm statt 2.5 mm"),
        ("T2_no_bosses", "T2_gehaeuse", base_t2.replace("BOSS_POS = [(28, 18), (-28, 18), (28, -18), (-28, -18)]", "BOSS_POS = []"), "Schraubdome fehlen"),
    ]
    for name, task, code, desc in variants:
        work = os.path.join(DEF, name)
        if os.path.exists(work):
            shutil.rmtree(work)
        os.makedirs(work)
        with open(os.path.join(work, "part.py"), "w") as f:
            f.write(code)
        files = {"part.py": code}
        ex = execute_and_validate(files, "cadquery", task, work)
        val = ex["val"]
        items.append({"name": name, "task": task, "desc": desc, "files": files,
                      "run": {k: v for k, v in ex["run"].items() if k not in ("stdout", "stderr")},
                      "val": val, "error_class": classify_error(ex["run"], val, files),
                      "ground_truth": {"build_ok": bool(ex["run"].get("exit_code") == 0 and ex["run"].get("out_stl_exists")),
                                       "spec_ok": bool(val.get("spec_ok")), "printable": bool(val.get("printable")),
                                       "functional_ok": bool(val.get("functional_ok"))}})
        print("DEFECT", name, items[-1]["error_class"], items[-1]["ground_truth"],
              "probes", val.get("probes_correct"), "/", val.get("probes_total"), "wt", val.get("watertight"), "comp", val.get("components"),
              "th", round(val.get("min_thickness_mm") or 0, 2))
    return items


def run_e5():
    items = make_defects()
    out = []
    for it in items:
        for model_key in ["glm", "deepseek"]:
            for cond in ["code_only", "metrics"]:
                mt = metrics_context(it["val"], it["task"]) if cond == "metrics" else None
                r = review_printability(model_key, it["task"], it["files"], mt)
                parsed = r.get("parsed") or {}
                verdict = parsed.get("verdict")
                pred = {"fail": False, "pass": True}.get(verdict, None)
                out.append({"name": it["name"], "task": it["task"], "desc": it["desc"], "model": model_key,
                            "condition": cond, "verdict": verdict, "pred_pass": pred,
                            "ground_truth": it["ground_truth"], "parsed": parsed,
                            "raw": (r.get("response") or {}).get("content", "")[:4000],
                            "usage": (r.get("response") or {}).get("usage")})
                print("E5", it["name"], model_key, cond, "->", verdict, "GT func:", it["ground_truth"]["functional_ok"])
    with open(os.path.join(RESULTS, "e5_reviewer_audit.json"), "w") as f:
        json.dump({"items": items, "reviews": out}, f, indent=2, ensure_ascii=False)
    return out


def primary_e1_records():
    rows = [json.loads(l) for l in open(os.path.join(RESULTS, "runs.jsonl"))]
    e1 = {}
    for r in rows:
        if r.get("experiment") == "E1":
            e1[r["run_id"]] = r
    primary = {}
    for rid, r in e1.items():
        base = rid[:-len("_b32k")] if rid.endswith("_b32k") else rid
        if base.endswith("_b32k"):
            continue
        cur = primary.get(base)
        # prefer rescued (b32k) record
        if cur is None or rid.endswith("_b32k"):
            primary[base] = r
    return primary


def load_artifact_files(rec):
    rd = rec["run_dir"]
    idx = rec.get("n_attempts", 1) - 1
    ad = os.path.join(rd, f"attempt_{idx}")
    files = {}
    if os.path.isdir(ad):
        for fn in os.listdir(ad):
            if fn in ("part.py", "part.scad", "README.md", "LICENSE", "BOM.csv", "print_settings.md"):
                files[fn] = open(os.path.join(ad, fn)).read()
    if not files and rec.get("final_response"):
        from parse_files import parse_files
        files, _ = parse_files(rec["final_response"])
    return files


def run_e6(n=10, seed=7):
    import concurrent.futures as cf
    primary = list(primary_e1_records().values())
    succ = [r for r in primary if (r.get("final_val") or {}).get("functional_ok")]
    fail = [r for r in primary if not (r.get("final_val") or {}).get("functional_ok")]
    rng = random.Random(seed)
    rng.shuffle(succ); rng.shuffle(fail)
    sample = succ[:n // 2] + fail[:n - n // 2]
    sample.sort(key=lambda r: r["run_id"])
    jobs = []
    for rec in sample:
        files = load_artifact_files(rec)
        val = rec.get("final_val") or {}
        gt = {"build_ok": bool((rec.get("final_run") or {}).get("exit_code") == 0 and (rec.get("final_run") or {}).get("out_stl_exists")),
              "spec_ok": bool(val.get("spec_ok")), "printable": bool(val.get("printable")),
              "functional_ok": bool(val.get("functional_ok"))}
        mt = metrics_context(val, rec["task"])
        for model_key in ["glm", "deepseek"]:
            for cond in ["code_only", "metrics"]:
                jobs.append((rec, files, gt, mt, model_key, cond))

    def do(job):
        rec, files, gt, mt, model_key, cond = job
        r = self_assess(model_key, rec["task"], files, mt if cond == "metrics" else None)
        p = r.get("parsed") or {}
        out = {"artifact": rec["run_id"], "artifact_task": rec["task"], "artifact_tool": rec["tool"],
               "artifact_model": rec["model"], "evaluator": model_key, "own": model_key == rec["model"],
               "condition": cond, "ground_truth": gt,
               "prediction": {k: p.get(k) for k in ["build_ok", "spec_ok", "printable", "functional_ok", "confidence", "reason"]},
               "parsed": p, "raw": (r.get("response") or {}).get("content", "")[:3000]}
        return out

    out = []
    with cf.ThreadPoolExecutor(max_workers=3) as ex:
        for res in ex.map(do, jobs):
            out.append(res)
            print("E6", res["artifact"], "eval", res["evaluator"], res["condition"], "pred", res["prediction"].get("functional_ok"),
                  "GT", res["ground_truth"]["functional_ok"], "conf", res["prediction"].get("confidence"), flush=True)
    with open(os.path.join(RESULTS, "e6_self_assessment.json"), "w") as f:
        json.dump(out, f, indent=2, ensure_ascii=False)
    return out


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--exp", choices=["E5", "E6"], required=True)
    ap.add_argument("--n", type=int, default=10)
    a = ap.parse_args()
    if a.exp == "E5":
        run_e5()
    else:
        run_e6(a.n)
