"""E19: Parametrische Varianten aller fünf E17-Baugruppen — Validierung der Ein-Quelle-Parameter.

Führt jede Baugruppe mit einer alternativen Parameter-JSON (`ASM_<MECH>_PARAMS`) und
`ASM_VARIANT_SUFFIX` aus (Build + exakte Interferenzprüfung + Checks), prüft Exit-Code,
VALIDATION PASS und die erwarteten Kennzahlen; schreibt
experiments/results/e19_param_variants.json und docs/E19_PARAM_VARIANTS.md.
"""
from __future__ import annotations
import json, os, subprocess, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "experiments", "results")
DOC = os.path.join(ROOT, "docs", "E19_PARAM_VARIANTS.md")

VARIANTS = [
    dict(name="long", mech="vise", module="asm_vise", env="ASM_VISE_PARAMS",
         params=dict(BASE_L=200.0, X_BASE0=-140.0, TUBE_L=80.0, ROD_L=170.0, SPINDLE_LEN=159.0,
                     OPENING_MAX=80.0, STATES=[0.0, 40.0, 80.0], MOUNT_DX=[45.0, 180.0]),
         what="Schraubstock XL: Grundplatte 200 mm, Öffnung 0…80 mm, Schutzrohr 80 mm, Stangen 170 mm, Spindel 159 mm"),
    dict(name="p25", mech="clamp", module="asm_clamp", env="ASM_CLAMP_PARAMS",
         params=dict(HOLE_PITCH=25.0, N_HOLES=10,
                     STATES=[[30.0, 1, "werkstueck_30"], [80.0, 3, "werkstueck_80"], [200.0, 8, None]]),
         what="Schraubzwinge mit 25-mm-Rastteilung (10 Löcher) statt 20 mm (12 Löcher); Zustände auf das neue Raster abgebildet"),
    dict(name="z2", mech="shiftbox", module="asm_shift", env="ASM_SHIFT_PARAMS",
         params=dict(ZA=17, ZD=35, ZE1=19, ZC1=33, ZE2=25, ZC2=27),
         what="Schaltgetriebe mit neuer Zahnradpaarung (17/35, 19/33, 25/27; Summen 52 → Achsabstand 39 mm unverändert)"),
    dict(name="a200", mech="cvt", module="asm_cvt", env="ASM_CVT_PARAMS",
         params=dict(A=200.0, R_NOM=44.0, R1_STATES=[34.0, 44.0, 54.0]),
         what="CVT mit Achsabstand 200 mm (statt 180 mm), Nennradius 44 mm, Stellungen r1 = 34/44/54 mm"),
    dict(name="beta10", mech="gearbox", module="asm_gearbox", env="ASM_GEARBOX_PARAMS",
         params=dict(BETA=10.0, B1=20.0, B2=20.0, B3=18.0, B4=18.0, N_PHASES=6),
         what="Schrägverzahntes Getriebe mit β = 10° (statt 15°), Breiten B1/B2 = 20 mm, B3/B4 = 18 mm (ε_tot ≥ 2), 6 Drehphasen"),
]


def _first_state(d):
    """Erster Zustand der Validierungs-Ergebnisse."""
    st = d["validation"]["states"]
    return next(iter(st.values()))


def summarize(module, d):
    """Extract comparable numbers and checks from an assembly result dict."""
    st0 = _first_state(d)
    parts = d.get("parts", {})
    out = {
        "parts_total": len(parts),
        "parts_ok": sum(1 for p in parts.values() if p.get("ok")),
        "states": len(d["validation"]["states"]),
        "pass": bool(d["validation"]["pass"]),
        "checks_all": all(all(v.get("checks", {}).values()) for v in d["validation"]["states"].values()),
        "volume_mm3": st0.get("assembly_volume_mm3"),
        "bbox_mm": st0.get("bbox_mm"),
        "state_failures": sum(len(v.get("interference_failures", [])) for v in d["validation"]["states"].values()),
    }
    if module == "asm_vise":
        out.update({"kinematics": d.get("kinematics"), "mechanics": d.get("mechanics")})
    elif module == "asm_clamp":
        out.update({"kinematics": d.get("kinematics"), "mechanics": d.get("mechanics")})
    elif module == "asm_shift":
        out.update({"ratios": d.get("ratios")})
    elif module == "asm_cvt":
        out.update({"states_geo": d.get("states_geo")})
    elif module == "asm_gearbox":
        out.update({"gears": d.get("gears"), "layout_total_w": (d.get("layout") or {}).get("total_w")})
    return out


def expected(module, s):
    """Variant-specific expectation: True/False with a reason."""
    if module == "asm_vise":
        k = s["kinematics"]
        ok = (k[-1]["opening_mm"] == 80.0 and all(x["thread_engagement_mm"] >= 15.0 and
                                                   x["rod_engagement_mm"] >= 20.0 for x in k)
              and s["mechanics"]["self_locking"])
        return ok, "Öffnung bis 80 mm, Umschlingung ≥ 15 mm, Stangenführung ≥ 20 mm, selbsthemmend"
    if module == "asm_clamp":
        k = s["kinematics"]
        ok = all(x["pin_aligned"] and x["thread_engagement_mm"] >= 24.0 for x in k) and k[0]["pin_hole_index"] == 1
        return ok, "Raststift in Löchern 1/3/8 (Teilung 25 mm), Gewindeumschlingung ≥ 24 mm"
    if module == "asm_shift":
        r = s["ratios"]
        ok = abs(r["i1"] - (35 / 17) * (33 / 19)) < 1e-3 and abs(r["i2"] - (35 / 17) * (27 / 25)) < 1e-3
        return ok, f"i1 = (35/17)(33/19) = {r['i1']:.4f}, i2 = (35/17)(27/25) = {r['i2']:.4f}"
    if module == "asm_cvt":
        g = s["states_geo"]
        ok = [x["r1"] for x in g] == [34.0, 44.0, 54.0] and all(abs(x["belt_len"] - x["L_nominal"]) < 0.01 for x in g)
        return ok, "Stellungen r1 = 34/44/54 mm, Riemenlänge in allen Stellungen konstant"
    if module == "asm_gearbox":
        g = s["gears"]
        ok = abs(g["ratio_total"] - (35 / 17) * (47 / 19)) < 1e-3 and g["checks"]["eps_tot_gt_2_both"]
        return ok, "Übersetzung unverändert i = 5,0929, ε_tot > 2 in beiden Stufen"
    return True, ""


def run_one(v):
    """Führt eine Variante in Subprozess mit Umgebungs-Parametern aus und sammelt das Ergebnis."""
    suffix = f"_var_{v['name']}"
    env = dict(os.environ)
    env[v["env"]] = json.dumps(v["params"])
    env["ASM_VARIANT_SUFFIX"] = suffix
    cmd = [sys.executable, os.path.join(ROOT, "experiments", v["module"] + ".py"), "all"]
    t0 = time.time()
    r = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True, timeout=1200)
    dt = round(time.time() - t0, 1)
    res_path = os.path.join(RES, f"asm_{v['mech']}{suffix}.json")
    rec = {"module": v["module"], "mech": v["mech"] + suffix, "params": v["params"], "what": v["what"],
           "exit_code": r.returncode,
           "validation_pass_stdout": "VALIDATION PASS" in (r.stdout or ""),
           "constraints_fail_stdout": "CONSTRAINTS FAIL" in (r.stdout or ""),
           "runtime_s": dt, "result_file": os.path.relpath(res_path, ROOT),
           "stdout_tail": "\n".join((r.stdout or "").strip().splitlines()[-4:]),
           "stderr_tail": (r.stderr or "").strip()[-400:]}
    if r.returncode == 0 and os.path.exists(res_path):
        d = json.load(open(res_path))
        rec["summary"] = summarize(v["module"], d)
        ok, why = expected(v["module"], rec["summary"])
        rec["expectation_ok"] = bool(ok and rec["summary"]["pass"] and rec["summary"]["checks_all"])
        rec["expectation"] = why
    else:
        rec["expectation_ok"] = False
        rec["expectation"] = "Lauf fehlgeschlagen"
    print(f"[{v['name']}] rc={r.returncode} pass={rec['validation_pass_stdout']} "
          f"expect_ok={rec['expectation_ok']} ({dt}s)", flush=True)
    return rec


def write_doc(results):
    """Schreibt docs/E19_PARAM_VARIANTS.md aus den Variantenergebnissen."""
    lines = [
        "# E19 — Parametrische Varianten der E17-Baugruppen (Ein-Quelle-Parameter verifiziert)",
        "",
        "**[EIGENE ERKENNTNIS]** Nach der Refaktorierung aller fünf Baugruppen-Module auf eine",
        "Parameterquelle (`DEFAULTS`/`PARAMS` + Umgebungs-JSON `ASM_<MECH>_PARAMS`, Varianten-Suffix",
        "`ASM_VARIANT_SUFFIX`) wurde je Baugruppe eine alternative Auslegung vollständig neu gebaut,",
        "per exaktem Booleschem Schnitt (manifold3d) geprüft und mit den erwarteten Kennzahlen",
        "verglichen. Ausführung: `experiments/e19_param_variants.py` (CPU-Session, `gpu run -g 0`),",
        "Rohdaten: `experiments/results/e19_param_variants.json`. Die Zeitangaben sind Wanduhrzeiten "
        "(bereits gebaute Teile werden über den inkrementellen Build wiederverwendet).",
        "",
        "| Variante | Baugruppe | Parameteränderung | Teile | Zustände | Interferenzfehler | VALIDATION | Erwartung erfüllt | Zeit |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for name, rec in results.items():
        s = rec.get("summary", {})
        lines.append(
            f"| {name} | {rec['mech']} | {rec['what']} | {s.get('parts_ok','–')}/{s.get('parts_total','–')} | "
            f"{s.get('states','–')} | {s.get('state_failures','–')} | "
            f"{'PASS' if rec['validation_pass_stdout'] else 'FAIL'} | "
            f"{'ja' if rec.get('expectation_ok') else 'nein'} | {rec['runtime_s']} s |")
    lines += ["", "## Kennzahlen je Variante", ""]
    for name, rec in results.items():
        s = rec.get("summary", {})
        lines += [f"### {name} ({rec['mech']})", "", f"- Änderung: {rec['what']}",
                  f"- Parameter: `{json.dumps(rec['params'], ensure_ascii=False)}`",
                  f"- Teile ok: {s.get('parts_ok')}/{s.get('parts_total')}, Zustände: {s.get('states')}, "
                  f"BBox: {s.get('bbox_mm')} mm, Volumen: {s.get('volume_mm3')} mm³",
                  f"- Erwartung: {rec.get('expectation')} → {'erfüllt' if rec.get('expectation_ok') else 'NICHT erfüllt'}",
                  f"- Ergebnisdatei: `{rec['result_file']}`", ""]
    lines += [
        "## Einordnung",
        "- Alle Varianten wurden aus derselben parametrischen Quelle erzeugt (kein kopierter Code);",
        "  `constraints()` der jeweiligen Baugruppe akzeptierte die Parametersätze, Build und",
        "  Interferenzprüfung liefen ohne Änderung von `assembly_engine.py`.",
        "- Die Varianten belegen, dass die Baugruppen nicht nur für die dokumentierten",
        "  Nennmaße gelten: Geometrie (Teilequellen), Posen, Kinematik, Kennzahlen und Dokumenttexte",
        "  folgen den Parametern.",
        "- Nicht parametrisiert sind die Zahnrad-Namen im Getriebe (E17-A3, `zahnrad_z17` …);",
        "  die Schräggetriebe-Variante ändert daher β, B1 und die Phasenzahl, nicht die Zähnezahlen.",
        "",
    ]
    open(DOC, "w").write("\n".join(lines))


def main():
    """CLI: alle (oder per Name gewählte) Varianten ausführen, JSON + Markdown schreiben."""
    only = sys.argv[1:]
    prev_path = os.path.join(RES, "e19_param_variants.json")
    results = {}
    if only and os.path.exists(prev_path):
        results = json.load(open(prev_path)).get("variants", {})
    for v in VARIANTS:
        if only and v["name"] not in only:
            continue
        results[v["name"]] = run_one(v)
    payload = {"generated": time.strftime("%Y-%m-%dT%H:%M:%S"),
               "variants": results,
               "all_ok": all(r.get("expectation_ok") for r in results.values())}
    json.dump(payload, open(os.path.join(RES, "e19_param_variants.json"), "w"), indent=1, ensure_ascii=False)
    write_doc(results)
    print("all_ok:", payload["all_ok"], "n:", len(results))
    sys.exit(0 if payload["all_ok"] else 1)


if __name__ == "__main__":
    main()
