"""Final integrity check for the publication: citation keys, arXiv metadata, artifacts."""
import json, os, re, sys, urllib.request, xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
pub = open(os.path.join(ROOT, "publication", "PUBLICATION.md")).read()
refs = json.load(open(os.path.join(ROOT, "literature", "references.json")))
known = {r["key"] for r in refs["literature"] + refs["software"] + refs["standards"]}
cited = set(re.findall(r"\[([a-z][a-z0-9_]+)\]", pub))
missing = sorted(cited - known)
unused = sorted(known - cited)

lines = ["# Publikations-Integritätscheck\n",
         f"Zitierte Schlüssel: {len(cited)}; bekannte Quellen: {len(known)}.",
         f"Fehlende Schlüssel: {missing if missing else 'keine'}.",
         f"Nicht zitierte Quellen: {unused if unused else 'keine'}."]
print("\n".join(lines))

# Re-verify all arXiv IDs in references.json via arXiv API
ids = [r["arxiv_id"] for r in refs["literature"]]
url = "https://export.arxiv.org/api/query?id_list=" + ",".join(ids) + "&max_results=100"
req = urllib.request.Request(url, headers={"User-Agent": "ai-cad-research/1.0"})
with urllib.request.urlopen(req, timeout=60) as resp:
    root = ET.fromstring(resp.read())
ns = {"a": "http://www.w3.org/2005/Atom"}
found = {}
for e in root.findall("a:entry", ns):
    aid = e.find("a:id", ns).text.split("/abs/")[-1].split("v")[0]
    found[aid] = " ".join(e.find("a:title", ns).text.split())
bad = []
for r in refs["literature"]:
    t = found.get(r["arxiv_id"])
    if not t:
        bad.append((r["key"], "missing"))
    elif re.sub(r"[^a-z0-9]+", " ", t.lower()).strip() != re.sub(r"[^a-z0-9]+", " ", r["title"].lower()).strip():
        bad.append((r["key"], f"title mismatch: {t}"))
lines.append(f"arXiv-Recheck: {len(refs['literature'])} IDs, Probleme: {bad if bad else 'keine'}.")
print("arXiv recheck problems:", bad)

# Artifact checks
checks = {
    "runs.jsonl": "experiments/results/runs.jsonl",
    "microbench.json": "experiments/results/microbench.json",
    "e5_reviewer_audit.json": "experiments/results/e5_reviewer_audit.json",
    "e6_self_assessment.json": "experiments/results/e6_self_assessment.json",
    "e9_open_brief.json": "experiments/results/e9_open_brief.json",
    "references.json": "literature/references.json",
    "GOAL_LOG.md": "logs/GOAL_LOG.md",
    "CRITIC_REVIEW.md": "docs/CRITIC_REVIEW.md",
    "ambitious_summary.json": "experiments/results/ambitious_summary.json",
    "n1_slice.json": "experiments/results/n1_slice.json",
    "SLICER_VALIDATION.md": "docs/SLICER_VALIDATION.md",
    "ENVIRONMENT.md": "docs/ENVIRONMENT.md",
    "asm_vise.json": "experiments/results/asm_vise.json",
    "asm_clamp.json": "experiments/results/asm_clamp.json",
    "asm_gearbox.json": "experiments/results/asm_gearbox.json",
    "asm_shiftbox.json": "experiments/results/asm_shiftbox.json",
    "asm_cvt.json": "experiments/results/asm_cvt.json",
    "e17_tool_assembly.json": "experiments/results/e17_tool_assembly.json",
    "ASSEMBLY_VISE.md": "docs/ASSEMBLY_VISE.md",
    "ASSEMBLY_CLAMP.md": "docs/ASSEMBLY_CLAMP.md",
    "ASSEMBLY_GEARBOX.md": "docs/ASSEMBLY_GEARBOX.md",
    "ASSEMBLY_SHIFTBOX.md": "docs/ASSEMBLY_SHIFTBOX.md",
    "ASSEMBLY_CVT.md": "docs/ASSEMBLY_CVT.md",
    "ASSEMBLY_TOOLS.md": "docs/ASSEMBLY_TOOLS.md",
    "hardware/schraubstock/BOM.csv": "hardware/schraubstock/BOM.csv",
    "hardware/cvt/BOM.csv": "hardware/cvt/BOM.csv",
    "e18_e17_matrix.json": "experiments/results/e18_e17_matrix.json",
    "e18_e17_matrix_summary.json": "experiments/results/e18_e17_matrix_summary.json",
    "e18_e17_tool_matrix": "docs/E18_E17_TOOL_MATRIX.md",
    "maintainability_baseline.json": "experiments/results/maintainability_baseline.json",
    "e19_param_variants.json": "experiments/results/e19_param_variants.json",
    "E19_PARAM_VARIANTS.md": "docs/E19_PARAM_VARIANTS.md",
    "maintainability_final.json": "experiments/results/maintainability_final.json",
    "MAINTAINABILITY.md": "docs/MAINTAINABILITY.md",
    "e20_vise_all_tools.json": "experiments/results/e20_vise_all_tools.json",
    "e20_vise_all_tools_summary.json": "experiments/results/e20_vise_all_tools_summary.json",
    "E20_VISE_ALL_TOOLS.md": "docs/E20_VISE_ALL_TOOLS.md",
}
ok = []
for name, rel in checks.items():
    p = os.path.join(ROOT, rel)
    status = os.path.exists(p) and os.path.getsize(p) > 0
    ok.append((name, status, os.path.getsize(p) if os.path.exists(p) else 0))
    if not status:
        print("MISSING ARTIFACT", rel)
lines.append("Artefakte: " + ", ".join(f"{n}={'OK' if s else 'FEHLT'} ({b} B)" for n, s, b in ok))
rows = [json.loads(l) for l in open(os.path.join(ROOT, "experiments", "results", "runs.jsonl"))]
import collections
exp = collections.Counter(r.get("experiment", "?") for r in rows)
lines.append(f"Runs in runs.jsonl: {len(rows)}; nach Experiment: {dict(exp)}")
lines.append(f"Goal-Checkpoints: {len(re.findall(r'^## Goal', open(os.path.join(ROOT, 'logs', 'GOAL_LOG.md')).read(), re.M))}")
# image links in the publication markdown must resolve
bad_img = []
for m in re.finditer(r"!\[[^\]]*\]\(([^)]+)\)", pub):
    rel = m.group(1)
    if rel.startswith("http"):
        continue
    if not os.path.exists(os.path.join(ROOT, "publication", rel)):
        bad_img.append(rel)
n_fig = len([f for f in os.listdir(os.path.join(ROOT, "publication", "figures")) if f.endswith(".png")])
lines.append(f"Bildlinks in PUBLICATION.md: {len(re.findall(r'!\[', pub))} Links, fehlende: {bad_img if bad_img else 'keine'}; PNG-Dateien: {n_fig}.")
print("image links problems:", bad_img, "figures:", n_fig)
open(os.path.join(ROOT, "docs", "PUBLICATION_CHECK.md"), "w").write("\n".join(lines) + "\n")
print("\n".join(lines[-4:]))
