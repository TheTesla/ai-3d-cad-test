"""E12: let both LLMs solve the complex D1 bearing-block task in all 7 CAD tools (single-shot).

Stages (keeps model calls in login shell, heavy CAD builds in a gpu run CPU session):
  # login shell:
  .venv/bin/python experiments/run_complex_llm.py --stage generate
  # session:
  gpu run --wait -g 0 -t 15m .venv/bin/python experiments/run_complex_llm.py --stage build

Prompts use the same role + verified cheatsheets as E1, max_tokens=32768, T=0.2, one attempt (no repair).
Validation uses the E11 D1 validator (exit 0 + STL, watertight, 1 component, bbox ±1.5 mm,
volume ±5 %, 14 probes).
"""
from __future__ import annotations
import argparse, json, os, sys, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "experiments"))
import harness
import complex_benchmark as cb
from parse_files import parse_files

TOOLS = cb.TOOLS
MODELS = ["glm", "deepseek"]
PARTS = ["D1_lagerbock", "D2_gehaeuse", "D3_griff"]
RUN_BASE = os.path.join(ROOT, "experiments", "llm_complex")
MANIFEST = os.path.join(ROOT, "experiments", "results", "complex_llm_manifest.json")
RESULT = os.path.join(ROOT, "experiments", "results", "complex_llm.jsonl")

D1_SPEC = """Erstelle ein einteiliges, druckbares Bauteil in Millimetern (Z nach oben, Koordinaten wie angegeben):
1) Grundplatte: Quader 80 (X) x 40 (Y) x 8 (Z), x in [-40,40], y in [-20,20], z in [0,8].
2) Lagerblock: Quader 30 (X) x 36 (Y) x 32 (Z), x in [-15,15], y in [-18,18], z in [8,40] (steht mittig auf der Grundplatte).
3) Querbohrung: Zylinder entlang Y, Radius 10, Achse durch x=0, z=26; durch den gesamten Lagerblock (y von -19 bis 19), Öffnung auf beiden Y-Seiten.
4) Zwei Verstärkungsrippen: Quader je 12 (X) x 8 (Y) x 18 (Z), rechts x in [15,27] und links x in [-27,-15], jeweils y in [-4,4], z in [8,26] (seitlich am Lagerblock).
5) Zwei Montagebohrungen: Durchgangslöcher entlang Z, Durchmesser 7, bei (x=28, y=0) und (x=-28, y=0), durch die gesamte Grundplatte (z=0..8).
Alles ein zusammenhängender geschlossener Körper; keine zusätzlichen Körper; scharfe Kanten erlaubt.
Bauraum 220x220x250 mm, FDM 0.4 mm Düse. Akzeptanz: Bounding-Box 80 x 40 x 40 mm;
alle Bohrungen durchgängig; wasserdicht; Volumen ca. 51691 mm^3."""

D2_SPEC = """Erstelle ein offenes Elektronik-Gehäuse in Millimetern (Z nach oben, Koordinaten wie angegeben):
1) Außenquader 90 (X) x 60 (Y) x 35 (Z), x in [-45,45], y in [-30,30], z in [0,35].
2) Hohlraum nach oben offen: Innenmaß 85 (X) x 55 (Y), x in [-42.5,42.5], y in [-27.5,27.5], z von 3 bis 35 (Wandstärke 2.5, Boden 3).
3) Vier zylindrische Bossen innen an den Ecken: Durchmesser 8, Höhe 28, Zentren (x=±38, y=±23), z von 3 bis 31. Jeweils eine Sack-/Durchgangsbohrung Durchmesser 3.2 entlang Z durch Boden und Bosse, z von 0 bis 31.
4) Vier Lüftungsschlitze in der -Y-Wand (y=-30..-27.5): Breite 3 mm (X), Höhe 12 mm (Z von 12 bis 24), Zentren x=-18, -6, +6, +18.
5) Ein Kabelausschnitt in der +Y-Wand (y=27.5..30): 16 mm breit (x in [-8,8]), 8 mm hoch (z von 8 bis 16).
6) Vier Kühlrippen außen auf der +X-Seite: je 6 mm lang (x von 45 bis 51), 2 mm dick (Y), 20 mm hoch (z von 8 bis 28), Zentren y=-15, -5, +5, +15.
Alles ein zusammenhängender geschlossener Körper; scharfe Kanten erlaubt. Bauraum 220x220x250 mm.
Akzeptanz: Bounding-Box 96 x 60 x 35 mm (Rippen ragen bis x=51); wasserdicht; alle Schlitze/Bohrungen durchgängig; Volumen ca. 44312 mm^3."""

D3_SPEC = """Erstelle ein organisches Griff-Bauteil (Freiform) in Millimetern (Z nach oben):
1) Basisscheibe: Zylinder mit Radius 20, Höhe 6, z von 0 bis 6, Zentrum (x=0,y=0).
2) Stiel: Kette aus 5 Kugeln mit Radius 7, Zentren bei x=0, y=0, z = 8, 12.5, 17, 21.5, 26 (überlappend, bildet einen senkrechten Stiel).
3) Bogen: Kette aus 13 Kugeln mit Radius 5.5. Die Kugelzentren liegen in der XZ-Ebene (y=0) auf einem Halbkreis um (x=0, z=26) mit Radius 12: Winkel theta = 0°, 15°, 30°, ..., 180°, also x = 12*cos(theta), z = 26 + 12*sin(theta). Der Bogen sitzt oben auf dem Stiel auf.
Alle Kugeln überlappen, sodass ein zusammenhängender geschlossener Körper entsteht; scharfe Kanten erlaubt.
Bauraum 220x220x250 mm, FDM 0.4 mm Düse. Akzeptanz: Bounding-Box 40 x 40 x 43.5 mm;
wasserdicht; 1 Körper; Volumen ca. 15378 mm^3 (leichte Abweichung durch Blends erlaubt)."""

SPECS = {"D1_lagerbock": D1_SPEC, "D2_gehaeuse": D2_SPEC, "D3_griff": D3_SPEC}


def make_prompt(tool, part):
    titles = {"D1_lagerbock": "D1 Lagerbock (Mechanik / Präzision)",
              "D2_gehaeuse": "D2 Elektronik-Gehäuse", "D3_griff": "D3 Organischer Griff (Freiform)"}
    parts = [f"AUFGABE: {titles.get(part, part)} [E12]\n\n{SPECS[part]}"]
    parts.append(f"\nZIEL-CAD-TOOL: {tool} ({harness.TOOLS[tool]['label']}).\n"
                 f"Datei: part.{harness.TOOLS[tool]['ext']} muss beim Ausführen out.stl im aktuellen Verzeichnis erzeugen.")
    parts.append("\n--- CHEATSHEET (verifiziert) ---\n" + harness.read_cheatsheet(tool))
    parts.append("\nAntworte ausschließlich im Sentinel-Format:\n===FILE: DATEINAME===\n<Inhalt>\n===END FILE===\nKeine weitere Prosa.")
    return "\n".join(parts)


def load_manifest():
    if os.path.exists(MANIFEST):
        return {m["run_id"]: m for m in json.load(open(MANIFEST))}
    return {}


def save_manifest(m):
    json.dump(list(m.values()), open(MANIFEST, "w"), indent=2, ensure_ascii=False)


def generate(models, tools, parts):
    manifest = load_manifest()
    system = harness.read_role("cad_engineer")
    for part in parts:
        for model in models:
            for tool in tools:
                rid = f"E12_{part}_{tool}_{model}_r1"
                m = manifest.get(rid)
                if m and m.get("files") and os.path.exists(os.path.join(m["workdir"], "attempt_0", m["files"][0])):
                    print("skip existing", rid, flush=True)
                    continue
                wdir = os.path.join(RUN_BASE, rid)
                adir = os.path.join(wdir, "attempt_0")
                os.makedirs(adir, exist_ok=True)
                user = make_prompt(tool, part)
                messages = [{"role": "system", "content": system}, {"role": "user", "content": user}]
                json.dump(messages, open(os.path.join(wdir, "prompt.json"), "w"), ensure_ascii=False, indent=2)
                print("generate", rid, flush=True)
                resp = harness.call(model, messages, temperature=0.2, max_tokens=32768)
                open(os.path.join(wdir, "response_0.txt"), "w").write(resp.get("content", ""))
                if resp.get("reasoning"):
                    open(os.path.join(wdir, "reasoning_0.txt"), "w").write(resp.get("reasoning", ""))
                files, meta = parse_files(resp.get("content", "")) if resp.get("ok") else ({}, {"method": "api_error"})
                written = harness.write_files(files, adir) if files else []
                if files:
                    open(os.path.join(adir, "response.txt"), "w").write(resp.get("content", ""))
                rec = {"run_id": rid, "experiment": "E12", "task": part, "tool": tool, "model": model,
                       "workdir": wdir, "ok_api": bool(resp.get("ok")), "files": written,
                       "parse_meta": meta, "latency_s": resp.get("latency_s"),
                       "usage": resp.get("usage", {}), "model_id": resp.get("model"),
                       "error": resp.get("error"), "generated": datetime.datetime.now().isoformat(timespec="seconds")}
                manifest[rid] = rec
                save_manifest(manifest)
                print(f"  ok={resp.get('ok')} files={written} lat={resp.get('latency_s')}s "
                      f"usage={resp.get('usage', {}).get('completion_tokens')}", flush=True)


def classify(run, val, files, spec):
    if run.get("oom_guard_killed"):
        return "oom_guard"
    if not any(k.startswith("part.") for k in files):
        return "parse"
    if run.get("timed_out"):
        return "timeout"
    if run.get("exit_code") != 0:
        err = (run.get("stderr", "") + run.get("stdout", "")).lower()
        if any(w in err for w in ["syntaxerror", "syntax error", "parse error", "unexpected", "invalid"]):
            return "syntax"
        if any(w in err for w in ["attributeerror", "typeerror", "nameerror", "no attribute",
                                  "unknown command", "unknown parameter", "unexpected keyword"]):
            return "api"
        return "runtime"
    if not run.get("out_stl_exists"):
        return "no_output"
    if not val.get("load_ok"):
        return "mesh_load"
    if not val.get("watertight") or val.get("components") != 1:
        return "mesh"
    if val.get("bbox_err_mm", 99) > 1.5:
        return "spec_bbox"
    if val.get("volume_err_rel") is None or val["volume_err_rel"] > spec["vol_tol"]:
        return "spec_volume"
    if val.get("probe_acc", 0) < 1.0:
        return "spec_probes"
    return "ok"


def build(models, tools, parts):
    manifest = load_manifest()
    existing = {}
    if os.path.exists(RESULT):
        for line in open(RESULT):
            if line.strip():
                r = json.loads(line)
                existing[r["run_id"]] = r
    touched = []
    for part in parts:
        spec = cb.PARTS[part]
        for model in models:
            for tool in tools:
                rid = f"E12_{part}_{tool}_{model}_r1"
                m = manifest.get(rid)
                if not m:
                    print("missing manifest", rid)
                    continue
                wdir = os.path.join(m["workdir"], "attempt_0")
                files = m.get("files", [])
                stl = os.path.join(wdir, "out.stl")
                if os.path.exists(stl):
                    os.remove(stl)
                run = harness.run_tool(tool, wdir)
                val = cb.validate(stl, spec, variant=False) if run.get("out_stl_exists") else {
                    "stl_exists": False, "load_ok": False, "watertight": False, "components": None}
                err = classify(run, val, files, spec)
                spec_ok = bool(err == "ok")
                json.dump(run, open(os.path.join(wdir, "build_log.json"), "w"), ensure_ascii=False, indent=2)
                json.dump(val, open(os.path.join(wdir, "val.json"), "w"), ensure_ascii=False, indent=2)
                rec = {"run_id": rid, "experiment": "E12", "task": part, "tool": tool, "model": model,
                       "run_dir": os.path.dirname(wdir), "files": files, "n_attempts": 1,
                       "latency_total_s": m.get("latency_s"), "tokens_total": (m.get("usage") or {}).get("total_tokens"),
                       "prompt_tokens_total": (m.get("usage") or {}).get("prompt_tokens"),
                       "completion_tokens_total": (m.get("usage") or {}).get("completion_tokens"),
                       "final_error_class": err, "final_val": val, "final_run": run,
                       "spec_ok": spec_ok, "finished": datetime.datetime.now().isoformat(timespec="seconds")}
                existing[rid] = rec
                touched.append(rid)
                print(f"{rid}: {err} exit={run.get('exit_code')} t={run.get('time_s')} "
                      f"wt={val.get('watertight')} comp={val.get('components')} "
                      f"probe={val.get('probe_acc')} volerr={val.get('volume_err_rel')} bboxerr={val.get('bbox_err_mm')}",
                      flush=True)
    with open(RESULT, "w") as f:
        for rid in sorted(existing):
            f.write(json.dumps(existing[rid], ensure_ascii=False) + "\n")
    print("wrote", RESULT, "touched", len(touched))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=["generate", "build"], required=True)
    ap.add_argument("--models", nargs="+", default=MODELS)
    ap.add_argument("--tools", nargs="+", default=TOOLS)
    ap.add_argument("--parts", nargs="+", default=PARTS)
    a = ap.parse_args()
    if a.stage == "generate":
        generate(a.models, a.tools, a.parts)
    else:
        build(a.models, a.tools, a.parts)


if __name__ == "__main__":
    main()
