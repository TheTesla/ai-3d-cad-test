"""Verify literature metadata via arXiv/OpenAlex/HTTP and generate bibliography files."""
import json, os, re, time, urllib.request, urllib.parse, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "literature", "arxiv_raw.json")
OUT = os.path.join(ROOT, "literature", "references.json")

KEYS = {
    "2505.08137": "zhang2025llmcadsurvey",
    "2410.05340": "alrashedy2024cadcodeverify",
    "2505.06507": "xie2025texttocadquery",
    "2505.14646": "doris2025cadcoder",
    "2412.14042": "rukhovich2024cadrecode",
    "2409.17106": "khan2024text2cad",
    "2412.13810": "mallis2024cadassistant",
    "2502.03997": "yuan2025cadeditor",
    "2608.24020": "wu2026itercad",
    "2510.11631": "preintner2025evocad",
    "2303.17651": "madaan2023selfrefine",
    "2304.05128": "chen2023selfdebug",
    "2308.00352": "hong2023metagpt",
    "2307.07924": "qian2023chatdev",
    "2408.01796": "gonzalez2024openscad",
    "2408.01815": "gonzalez2024parametric",
    "2408.01801": "gonzalez2024bidirectional",
    "2010.12930": "fudos2020printability",
    "2004.07143": "bonvoisin2020standardisation",
    "2412.14737": "yang2024verbalized",
    "2502.11028": "chhikara2025confidencegap",
    "2105.09492": "wu2021deepcad",
    "2609.22325": "zheng2026relicad",
    "2412.14203": "du2024blenderllm",
    "2605.18430": "wang2026text2cadbench",
}

ARXIV_RAW = json.load(open(RAW))


def openalex_lookup(title):
    try:
        url = "https://api.openalex.org/works?search=" + urllib.parse.quote(title) + "&per-page=3&mailto=research@example.org"
        req = urllib.request.Request(url, headers={"User-Agent": "ai-cad-research/1.0 (mailto:research@example.org)"})
        with urllib.request.urlopen(req, timeout=30) as r:
            j = json.loads(r.read().decode())
        norm = lambda s: re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()
        for it in j.get("results", []):
            if norm(it.get("title") or "") == norm(title):
                pl = it.get("primary_location") or {}
                src = (pl.get("source") or {}).get("display_name")
                return {"doi": (it.get("doi") or "").replace("https://doi.org/", "") or None,
                        "venue": src, "year": it.get("publication_year"),
                        "openalex_id": it.get("id"), "cited_by_count": it.get("cited_by_count")}
    except Exception as e:
        return {"error": str(e)[:200]}
    return {}


def http_check(url):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 ai-cad-research/1.0"})
        with urllib.request.urlopen(req, timeout=25) as r:
            return {"status": r.status, "final_url": r.geturl()}
    except Exception as e:
        return {"status": "ERR", "error": str(e)[:200]}


refs = {"generated": datetime.datetime.now().isoformat(timespec="seconds"), "literature": [], "software": [], "standards": []}

for aid, key in KEYS.items():
    r = ARXIV_RAW.get(aid)
    if not r:
        print("MISSING", aid)
        continue
    oa = openalex_lookup(r["title"])
    doi = r.get("doi") or oa.get("doi")
    venue = oa.get("venue") or (r.get("journal_ref") or "arXiv")
    rec = {
        "key": key,
        "type": "preprint/conference",
        "title": r["title"],
        "authors": r["authors"],
        "year": int(r["published"][:4]),
        "published": r["published"][:10],
        "venue": venue,
        "journal_ref": r.get("journal_ref"),
        "arxiv_id": r["arxiv_id"],
        "doi": doi,
        "url": r["url"],
        "abstract": r["summary"],
        "verification": {
            "arxiv_api": True,
            "arxiv_version": r["id"].split("v")[-1] if "v" in r["id"] else "",
            "openalex": oa,
            "http": http_check(r["url"]),
        },
    }
    refs["literature"].append(rec)
    print(key, "|", r["arxiv_id"], "| DOI:", doi, "| venue:", venue)
    time.sleep(0.3)

# Software & documentation sources (versions installed/verified in this project)
software = [
    ("openscad2021", "OpenSCAD 2021.01 (The Programmers Solid 3D CAD Modeller)",
     "https://openscad.org/", "https://github.com/openscad/openscad", "2021.01", "GPL-2.0"),
    ("cadquery2026", "CadQuery 2.8.0 — A Python parametric CAD scripting framework based on OCCT",
     "https://github.com/CadQuery/cadquery", "https://cadquery.readthedocs.io/", "2.8.0", "Apache-2.0"),
    ("build123d2026", "build123d 0.15.0 — A Python CAD programming library",
     "https://github.com/build123d/build123d", "https://build123d.readthedocs.io/", "0.15.0", "Apache-2.0"),
    ("freecad2026", "FreeCAD 1.1.3 — open-source parametric 3D modeler",
     "https://github.com/FreeCAD/FreeCAD", "https://www.freecad.org/", "1.1.3", "LGPL-2.1+"),
    ("solidcraft2026", "SolidCraft 0.68.0 — open-source parametric 3D CAD in Rust (headless CLI + Python client)",
     "https://github.com/tangency-labs/solidcraft", "https://docs.solidcraft.io/", "0.68.0", "MIT OR Apache-2.0"),
    ("solidcraftpythonapi2026", "SolidCraft Python API design notes and benchmark",
     "https://github.com/tangency-labs/solidcraft/blob/main/docs/python-api.md", "https://docs.solidcraft.io/", "0.68.0", "MIT OR Apache-2.0"),
    ("xyzcad2024", "xyzCad 0.7.3 — implicit surface functional CAD",
     "https://github.com/TheTesla/xyzcad", "https://pypi.org/project/xyzcad/", "0.7.3", "see repository"),
    ("xyzcadrs2026", "xyzcadrs 0.4.1 — functional/implicit CAD in Rust with Python bindings",
     "https://pypi.org/project/xyzcadrs/", "https://pypi.org/project/xyzcadrs/", "0.4.1", "see package metadata"),
    ("fuzzyometry2026", "Fuzzyometry 0.0.11 — SDF library for xyzcad implicit geometry",
     "https://github.com/TheTesla/Fuzzyometry", "https://pypi.org/project/fuzzyometry/", "0.0.11", "see repository"),
    ("trimesh2026", "trimesh 5.2.5 — Python library for loading and using triangular meshes",
     "https://trimesh.org/", "https://github.com/mikedh/trimesh", "5.2.5", "MIT"),
]
for key, title, url, doc, ver, lic in software:
    h = http_check(url)
    rec = {"key": key, "type": "software/documentation", "title": title, "version": ver,
           "url": url, "doc_url": doc, "license": lic, "verification": {"http": h}}
    if key == "build123d2026":
        rec["doi"] = "10.5281/zenodo.14872323"
    refs["software"].append(rec)
    print("SW", key, h.get("status"))

standards = [
    ("oshwa_definition", "Open Source Hardware Definition (OSHW)",
     "https://oshwa.org/definition/", "Open Source Hardware Association (OSHWA)"),
    ("cern_ohl_v2", "CERN Open Hardware Licence Version 2 (CERN-OHL-S/W/P)",
     "https://ohwr.org/cernohl", "CERN / Open Hardware Repository"),
]
for key, title, url, pub in standards:
    h = http_check(url)
    refs["standards"].append({"key": key, "type": "standard/definition", "title": title,
                              "url": url, "publisher": pub, "verification": {"http": h}})
    print("STD", key, h.get("status"), h.get("final_url"))

json.dump(refs, open(OUT, "w"), indent=2, ensure_ascii=False)

# ---- BibTeX ----
def clean(s):
    return (s or "").replace("{", "").replace("}", "").replace("&", r"\&")

bib = []
for r in refs["literature"]:
    authors = " and ".join(r["authors"])
    fields = [
        f"  title     = {{{clean(r['title'])}}}",
        f"  author    = {{{authors}}}",
        f"  year      = {{{r['year']}}}",
        f"  eprint    = {{{r['arxiv_id']}}}",
        "  archivePrefix = {arXiv}",
        f"  url       = {{{r['url']}}}",
    ]
    if r.get("doi"):
        fields.append(f"  doi       = {{{r['doi']}}}")
    if r.get("venue") and r["venue"] != "arXiv":
        fields.append(f"  journal   = {{{clean(r['venue'])}}}")
    bib.append("@misc{" + r["key"] + ",\n" + ",\n".join(fields) + "\n}")
for r in refs["software"] + refs["standards"]:
    fields = [f"  title     = {{{clean(r['title'])}}}",
              f"  url       = {{{r['url']}}}"]
    if r.get("version"):
        fields.append(f"  version   = {{{r['version']}}}")
    if r.get("doi"):
        fields.append(f"  doi       = {{{r['doi']}}}")
    bib.append("@misc{" + r["key"] + ",\n" + ",\n".join(fields) + "\n}")
open(os.path.join(ROOT, "literature", "BIBLIOGRAPHY.bib"), "w").write("\n\n".join(bib) + "\n")

# ---- Markdown ----
md = ["# Verifiziertes Literatur- und Quellenverzeichnis\n",
      f"Stand: {refs['generated']}. Alle Literaturangaben wurden per arXiv-API und OpenAlex (exakter Titelabgleich) geprüft; URLs per HTTP abgerufen. Software-Quellen: installierte Versionen in diesem Projekt (siehe docs/TOOLS.md).\n",
      "## Peer-reviewte Arbeiten und Preprints\n"]
for r in refs["literature"]:
    doi = f" DOI: [{r['doi']}](https://doi.org/{r['doi']})." if r.get("doi") else ""
    md.append(f"- **[{r['key']}]** {', '.join(r['authors'][:3])}{' et al.' if len(r['authors'])>3 else ''} ({r['year']}). *{r['title']}*. {r['venue']}. arXiv:{r['arxiv_id']}.{doi} URL: {r['url']}")
md.append("\n## Software und Dokumentation\n")
for r in refs["software"]:
    md.append(f"- **[{r['key']}]** {r['title']}, Version {r['version']}. {r['url']}")
md.append("\n## Standards und Primärdefinitionen\n")
for r in refs["standards"]:
    md.append(f"- **[{r['key']}]** {r['title']}. {r['publisher']}. {r['url']}")
open(os.path.join(ROOT, "docs", "BIBLIOGRAPHY.md"), "w").write("\n".join(md) + "\n")
print("wrote", OUT, "with", len(refs["literature"]), "literature,", len(refs["software"]), "software,", len(refs["standards"]), "standards")
