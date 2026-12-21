# Deterministic execution reveals task-dependent limits of language models and CAD kernels in machine-generatable hardware design

**AI-CAD Research Lab** · 21 December 2026 · Technical preprint (Nature-style manuscript)

---

## Abstract

Large language models (LLMs) can generate computer-aided design (CAD) code, but claims of "printable", "watertight" or "specification-compliant" outputs are unreliable unless grounded in execution. We ask **which factors actually limit reliable, open-hardware-ready CAD generation from natural-language specifications: the language model, the CAD kernel, the evaluation protocol, or the engineering discipline?** Across 42 baseline cells (two local open-weight models × seven headless CAD kernels × three tasks) and a deterministic validator (mesh watertightness, single-body check, bounding box, volume, solid/void probes, overhang, wall thickness, documentation score), DeepSeek-V4.1-Flash produced 20/21 specification-compliant, printable parts versus 10/21 for GLM-5.3-Flash; the direction survived stricter analyses (14/21 vs 10/21) but the effect size depended on documented token-budget and cheatsheet corrections. A deterministic repair loop improved 30/42 to 35/42 (exact McNemar p = 0.0625; not significant). Role-based pipelines gave no quality gain at 4–6× token cost. On three complex reference workpieces built identically in all seven kernels (bearing block, finned enclosure, organic handle), all 21 tool–part combinations passed specification; FreeCAD led mechanics (98.6/100) and electronics (97.2), xyzcadrs led organic geometry (88.9), and fuzzy SDF blending gave the smoothest surfaces (0.7% sharp edges) at +3.3% volume. On the fully specified complex bearing block, GLM surprisingly solved 7/7 tool cells versus DeepSeek 6/7 (one OpenSCAD duplicate-body error), while on the organic handle each solved 12/14 cells overall. An ambitious gear workpiece (17-tooth stepped spur gear with hub, keyway and lightening holes, plus 19-tooth variant) was built identically in all seven kernels and passed in all 21 builds; OpenSCAD scored highest (90.8) on this geometry. We conclude that **deterministic execution, not prose self-assessment, must be the epistemic ground truth**, that model and kernel rankings are task-dependent rather than universal, and that a verification-driven workflow with versioned, semantically tested tool documentation is required for trustworthy open-source hardware generation.

---

## Research question and hypotheses

**Central question.** Under what conditions can open-weight LLMs convert an explicit mechanical specification into functionally valid, printable and Open Source Hardware (OSHW)-compliant CAD across diverse CAD kernels, and how do model capability, CAD-kernel capability and evaluation methodology interact?

We pre-specified four working hypotheses:
1. **H1 (verification hierarchy):** Model success rates drop substantially from build success to specification/functional success, and errors are predominantly semantic-geometric rather than syntactic.
2. **H2 (kernel comparison):** After controlling task, model and output format, kernel choice affects success less than model choice on simple parts, but kernel strengths diverge by engineering discipline on complex parts (precision mechanics/electronics vs. organic/freeform geometry).
3. **H3 (process interventions):** Deterministic repair feedback and role-based agent pipelines reduce semantic failures at measurable token cost; documentation quality is a causal factor.
4. **H4 (self-assessment):** LLM reviewers and self-assessments overclaim correctness without raw measurement evidence; deterministic metrics improve calibration.

---

## Results

### 1. Baseline: execution separates semantic geometry errors from build failures

In the 42-cell baseline (E1: two models, seven kernels — OpenSCAD, CadQuery, build123d, FreeCAD, SolidCraft, xyzcadrs and xyzcadrs+fuzzyometry — three tasks: pipe holder T1, electronics enclosure T2, OSHW bottle opener T3; T = 0.2, verified cheatsheets), **40/42 runs produced an STL**, but only **30/42** satisfied full specification. DeepSeek achieved **20/21** specification-compliant and printable cells (95%), GLM **10/21** (48%). At kernel level, OpenSCAD, CadQuery and FreeCAD led at 5/6, build123d, SolidCraft and xyzcadrs at 4/6, and xyzcadrs+fuzzyometry at 3/6. Error classes were `ok` 30, `spec_probes` 8, `spec_bbox` 1, `spec_volume` 1, `api` 1, `syntax` 1.

A sensitivity analysis exposed a token-budget artefact: 5/21 DeepSeek first runs consumed all 8,192 completion tokens in reasoning with empty content; at 32,768 tokens all five passed. Under the strict first-run rule DeepSeek fell to 14/21 (vs. GLM 10/21); with corrected fuzzyometry cheatsheet but no token rescue it was 17/21 vs. 10/21; under the primary rule 20/21 vs. 10/21. **The direction was robust, but the effect size was protocol-dependent** — a finding that would have been invisible without keeping truncated runs in the dataset.

### 2. Process interventions: repair helps directionally, roles do not help quality

- **Deterministic repair loop (E2):** 42 cells improved from 30/42 to **35/42** (83%); 5 improved, 0 worsened in the binary functional metric, exact McNemar **p = 0.0625** (not significant at α = 0.05). Seven cells exhausted three repair rounds (>20k tokens in one cell), and five GLM cells regressed from buildable to syntax errors — a failure mode hidden by the binary functional metric.
- **Cheatsheet grounding (E3):** without tool documentation, SolidCraft, xyzcadrs and fuzzyometry achieved **0/6** build/specification success; with verified cheatsheets the same combinations partly succeeded. An own documentation error (`max` instead of `min` for SDF union in fuzzyometry) caused 0/3 DeepSeek failures that flipped to 3/3 after correction — a lesson that cheatsheets must be tested semantically with reference probes.
- **Role pipeline (E4):** Spec Engineer → CAD Engineer → Reviewer → OSH Auditor achieved 10/12 on the matched subset, equal to single-shot E1 10/12 and below deterministic repair E2 11/12, at 14,391 median tokens versus 3,835 (E2) and 2,928 (E1). Reviewer verdicts included `unknown` and false failures; OSH auditor scores suffered a ceiling effect.
- **Reviewer and self-assessment calibration (E5/E6/E9):** with injected defects, both models detected 6/6 code-visible defects; without raw metrics each produced one false positive on clean references, with metrics both were 8/8 correct (n=8, only two clean references — exploratory). In self-assessment (n=6), GLM scored 5/6 without and 4/6 with metrics while mean confidence rose 75→89; DeepSeek improved 4/6→6/6 (confidence 80.7→93). Blind LLM judges diverged by model on open-brief designs (GLM judge 4/5 vs. DeepSeek judge 1–2.5/5 on GLM designs), confounded with objectively lower deterministic metrics.

### 3. Complex workpieces across all seven kernels reveal discipline-specific winners

To test kernel capability independent of LLM ability (E11), we authored identical parametric reference models in **all seven** kernels: D1 bearing block (Mechanics: base plate, upright block with transverse Ø20 bore, two ribs, two Ø7 mounting holes), D2 electronics enclosure (open housing 90×60×35, 2.5 mm walls, four bosses with Ø3.2 pilot holes, four vent slots, cable cut-out, four cooling fins), and D3 organic handle (base disc, stem of five r7 spheres, arch of thirteen r5.5 spheres on R12). Each was built twice plus one parametric variant (L 80→100; H 35→45; stem lift 26→36), validated deterministically, and scored on a 100-point rubric (accuracy 40, build time 15, RAM 10, parametricity 15, code effort 10, mesh robustness 10).

**All 21 tool×part combinations passed `spec_ok`**, including variants; differentiation came from speed, memory, code effort, parametric robustness and surface smoothness. Results:

| Kernel | D1 Mechanics | D2 Enclosure | D3 Organic | Mean | Ranks (D1/D2/D3) |
|---|---:|---:|---:|---:|---|
| FreeCAD | **98.6** | **97.2** | 87.0 | **94.3** | 1 / 1 / 3 |
| SolidCraft | 81.3 | 86.5 | 84.7 | 84.2 | 3 / 3 / 4 |
| OpenSCAD | 85.0 | 86.7 | 77.7 | 83.1 | 2 / 2 / 7 |
| xyzcadrs | 74.7 | 81.7 | **88.9** | 81.8 | 6 / 5 / 1 |
| build123d | 78.3 | 82.3 | 82.3 | 81.0 | 4 / 4 / 5 |
| CadQuery | 77.9 | 81.1 | 78.9 | 79.3 | 5 / 6 / 6 |
| xyzcadrs+fuzzy | 72.9 | 76.5 | 87.2 | 78.9 | 7 / 7 / 2 |

FreeCAD won mechanics (0.30 s build, exact volume) and electronics (0.61 s). OpenSCAD was runner-up in both (85.0/86.7) but slowest in organic geometry (66.8 s, 632 MB) because of CSG of many high-resolution spheres. **xyzcadrs** won organic geometry (0.81 s, exact volume); **xyzcadrs+fuzzyometry** was second (87.2) with the smoothest surface (0.7% edge fraction >45° vs. 0.9–1.8% for B-Rep/xyzcadrs) at +3.3% volume from SDF blends. SolidCraft was the most consistent all-rounder (ranks 3/3/4); build123d and CadQuery were mid-field with higher RAM (321–476 MB).

### 4. LLM bridge: task-dependent model reversal and a semantic CSG failure

In E12, both models solved the complex D1 bearing block in all seven kernels single-shot (T = 0.2, max_tokens 32768, role prompt + verified cheatsheet, no repair), validated identically. **GLM passed 7/7; DeepSeek 6/7** (median 2,170 tokens/2.4 s vs. 6,483/17.3 s). The sole failure — DeepSeek/OpenSCAD — was a semantic CSG bug: the model emitted a top-level `union()` containing the full body *plus* a `difference()` copy cutting the holes; OpenSCAD unions both top-level objects, so the uncut `union()` refilled the bore and mounting holes (volume +23.1%, 10/14 probes, bbox exact, `spec_volume`). On the organic D3 handle, GLM passed 5/7 and DeepSeek 6/7 (syntax, two-body mesh and runtime errors); across both complex parts each model passed 12/14 cells. This reverses the simple-task ranking of E1 (GLM 10/21 vs. DeepSeek 20/21) — with n=7 per cell, a descriptive observation (one discordant pair, exact McNemar p = 1.0), not a significance claim.

### 5. Ambitious engineering part: stepped spur gear in all seven kernels

We extended the benchmark to an ambitious power-transmission component, D4 (Getriebe/Zahnrad): a simplified 17-tooth stepped spur gear (module 2.5, face width 12 mm, hub Ø20×24 mm, Ø10 bore with keyway, six lightening holes), plus a 19-tooth parametric variant, implemented identically in **all seven** kernels (72 primitive tooth boxes, boolean cuts; 10 solid/void probes; analytic reference volume). **All seven kernels passed base and variant** (volume error 0.17–0.28%, bbox error 0.13–0.19 mm, 10/10 probes, watertight, one body, deterministic). Rubric scores: **OpenSCAD 90.8** (2.64 s, 70 MB), FreeCAD 89.3 (2.46 s, 86 MB), xyzcadrs 88.0 (1.01 s), xyzcadrs+fuzzy 87.9, SolidCraft 85.9 (1.63 s), build123d 81.2, CadQuery 81.0 (476 MB). Kernel differences persist in efficiency and code effort (17–41 LOC) while correctness saturates.

### 6. Further ambitious workpieces: pump impeller, pleated filter and sprocket

D5 (Kreiselpumpe-Laufrad: back disc Ø70×4, hub Ø20×18, six radial vanes, six balance holes), D6 (Faltenfilter: inner tube Ø24/Ø20×40, 24 pleat plates 15×1.4×40, end caps Ø56×4) and D7 (Kettenrad: 12 coarse teeth, hub Ø28×22, bore Ø12 with keyway, six lightening holes) were implemented identically in all seven kernels with parametric variants (shorter vanes, height 40→50, 13 teeth). **All 21 tool×part combinations passed specification and variant checks.** Rubric winners: FreeCAD for the pump impeller (96.6) and sprocket (93.5); OpenSCAD for the pleated filter (92.5) and spur gear (90.8); SolidCraft was runner-up for filter (91.4) and consistently top-three; xyzcadrs/fuzzyometry trailed on thin pleats (76.9–77.0) due to volume/effort trade-offs. Across all seven E16/D4–D7 parts, correctness saturates while efficiency and code effort determine differences.

---

### 7. Equation-driven geometry, fillets and chamfers (D8–D12)

Five further workpieces were implemented in all seven kernels with parametric variants: a
shell-and-tube heat exchanger (D8: two tube sheets Ø60×6, seven Ø6 tubes, two nozzles), a flange
coupling (D9: two Ø50×8 flanges, hub, Ø10 bore with keyway, four bolt holes), a pillow block
(D10: 80×26×8 base, Ø36×26 housing, Ø24 bore, two webs, two mounting holes), an involute spur
gear (D11: module 3, N=15, pressure angle 20°, hub, keyway, six lightening holes) and a rounded
clamp plate with chamfered bores (D12: 60×40×12, all twelve outer edges R3, one Ø16 and four Ø6
holes with 1.5 mm chamfers). **All 35 tool×part combinations passed specification and variant
checks** (watertight, one body, bbox ±1.5 mm, volume ±5 %, 11–14 probes, 100 % probe accuracy).
FreeCAD won D8–D10 and D12 (95.8–97.8 points); on D11 FreeCAD scored 89.3, SolidCraft 88.1, the
implicit kernels 85–86 and OpenSCAD 83.8.

D11 deliberately replaces the simplified stepped teeth of D4 with true involute flanks computed
from the involute equation inv(α)=tan α−α, with half-width φ(r)=π/(2N)+inv(α)−inv(acos(r_b/r)).
Each kernel was exercised at its strongest: B-spline flanks with true tip and root arcs in
CadQuery, build123d and FreeCAD; the native `gear.insert` involute generator in SolidCraft; a
point polygon in OpenSCAD (which has no spline primitive); and an analytic implicit field
evaluating the same inv() expression in xyzcadrs. **A naive single periodic spline through all
270 profile points made OCC run 32–45 s and use about 1.8 GB RAM (killed by the memory guard in a
4 GB session), whereas the idiomatic per-flank B-spline construction took 1.0 s / 104 MB in
FreeCAD and 2.0 s / 325 MB in build123d.** D12 tested edge blending: native fillet/chamfer
operations in CadQuery, build123d, FreeCAD and SolidCraft, a hull of eight spheres plus cone cuts
in OpenSCAD, and an exact rounded-box SDF with an analytic chamfer radius in xyzcadrs all matched
the analytic Steiner rounded-box volume within 0.05 %; OpenSCAD's hull approach cost 15 s versus
0.6–1.6 s for native blending. The lesson for benchmark design is that each tool must be used
through its idiomatic high-level capabilities — equation-driven curves, native gear features,
fillets and chamfers — not through its weakest primitive.

### 8. Layer-wise printability check (N1)

The binary printability proxy (overhang surface fraction, wall thickness) does not reveal support
needs in a specific build orientation. We therefore sliced all 63 base STLs of D4–D12 in 0.2 mm
layers (0.25 mm raster) and measured the first-layer contact area, unsupported area per layer
(material farther than dz from the layer below, i.e. >45° overhang), split into true overhangs
(inscribed radius ≥5 mm) and bridges (<5 mm), and thin-wall area (<1.0 mm by morphological
opening). **D4, D5, D7 and D11 are essentially support-free** (true overhang area 0–0.4 mm²);
D12 shows only 58–103 mm² of chamfer run-out classified as bridge. D6 (~1 282 mm² top cap) and
D10 (~504 mm² housing underside) need bridges only. **D8 (2 516–2 524 mm²: the upper tube sheet
stands free over the tube bundle) and D9 (1 374–1 419 mm²: the upper flange overhangs the hub)
contain true overhangs and are not printable lying down without supports** — a fact invisible in
`spec_ok` and in the old proxy. First-layer contact areas are 1 155–3 678 mm²; the implicit
kernel gives up to ~5 % smaller contact areas (marching-cubes resolution 0.5 mm). This remains a
virtual-slicer proxy without G-code or a real slicer.

### 9. Multi-part mechanism assemblies with kinematics and interference checking (E17)

Five complete machine assemblies were built as parametric B-Rep models, placed rigidly in several
kinematic states and checked pairwise with exact boolean intersection:
a 13-part parallel bench vise (opening s=0/30/60 mm, TR16×4 spindle, self-locking 5.20°<6.84°,
0 interference), an 8-part F-clamp with a 20 mm-pitch locking bar and TR12×3 swivel-pad screw
(openings 30/80/200 mm), a 23-part two-stage helical gearbox (m_n=2, β=15°, α=20°; z17→z35 and
z19→z47, i=5.0929; true involute helical teeth, opposite hands, total contact ratio 2.11/2.15;
12 rotation phases, 0 interference), a 25-part constant-mesh 2-speed+neutral gearbox with dog
clutch (coaxial input/output, i1=5.078, i2=3.110; 6 shift/angle states, 0 interference) and a
12-part V-belt CVT (sheaves Ø120, cone half-angle 12.4°, centre distance 180 mm, constant belt
length 623.894 mm; r2 solved from the belt-length equation; i=r2/r1 = 1.604/1.000/0.670 at
±2 mm sheave shift; belt-plane misalignment ≤0.15 mm). Across all five assemblies more than 40
states were validated with zero interferences. **A verified tool comparison (docs/ASSEMBLY_TOOLS.md)
shows that FreeCAD, CadQuery, build123d and SolidCraft support multi-part documents (CadQuery and
SolidCraft expose constraint/joint APIs; SolidCraft additionally motion simulation), whereas
OpenSCAD only imports and places STLs and xyzcadrs failed to render two separate islands in one
field (one box missing).** Open hardware packages (BOM, build instructions, CERN-OHL-S-2.0
notice) are provided under `hardware/`.

**Tool-success matrix for the E17 components (E18).** Four representative assembly
components (vise body, helical involute gear z17, clamp bar with 12 locking holes, CVT cone
sheave) were rebuilt in all seven tools and validated against CadQuery B-Rep references
(docs/E18_E17_TOOL_MATRIX.md). All 28 builds completed watertight as single bodies; 27/28 met the
full specification (100 % probes, bbox ≤1 mm, volume in tolerance), the only partial being
SolidCraft's helical gear (native `gear.insert` yields a spur gear about the Z axis: 53.9/100,
vol.err 1.9 %, bbox offset 23.2 mm). Mean scores: FreeCAD 95.8, OpenSCAD 89.9, build123d 87.5,
xyzcadrs 87.2, xyzcadrs+fuzzyometry 87.0, CadQuery 86.9, SolidCraft 84.0. FreeCAD is fastest on
CSG components (0.20–0.61 s), SolidCraft fastest overall (0.51 s mean), whereas CadQuery/build123d
provide the exact B-Rep references at 305–543 MB peak RAM; xyzcadrs models the involute helical
gear analytically as an implicit field in 1.0 s with 0.025 % volume error.

**Parametric regeneration and maintainability (E19).** All five E17 assemblies were
refactored to a single parameter source (DEFAULTS/PARAMS plus environment-JSON overrides and a
variant suffix) with generated part sources and pre-build constraint checks; nominal results
stayed numerically identical. Five alternative designs — a 200 mm XL vise (0–80 mm opening), a
25-mm-pitch clamp, a re-geared shift gearbox (17/35, 19/33, 25/27), a 200 mm CVT and a β = 10°
helical gearbox — rebuilt and validated with zero interference, exposing three latent defects
(spindle-tip collision in the XL tube, ε_tot < 2 at β = 10°, and a sign error in the gearbox
phase-rotation check). Numeric-literal duplication in the assembly modules fell by 41 %
(512→302) and docstring coverage rose from 0–18 % to 32–100 %.

**Complete multi-part vise in all seven tools (E20).** To close the gap that the E17
assemblies existed only as CadQuery B-Rep, all 13 parts of the vise were rebuilt idiomatically
in all seven tools at full detail and validated against the reference (91/91 part builds
watertight, single body, 100 % probes, volume within tolerance, bbox ≤ 1 mm). Assembling each
tool's parts with the reference poses and checking exact boolean interference in three states
(0/30/60 mm) passes for five tools (0 failures); xyzcadrs(+fuzzyometry) show a 0.39 mm³ overlap
at the 0.15 mm nut–pocket clearance because the implicit field was rendered at 0.35/0.15 mm
resolution (finer 0.2/0.1 mm raised the body to 12 s/1.6 GB and the assembly check ran out of
memory in the 4 GB session). Mean part scores: FreeCAD 98.7 (3.7 s total), OpenSCAD 94.2,
SolidCraft 90.9, build123d 86.7, CadQuery 86.3, xyzcadrs 85.3, xyzcadrs+fuzzyometry 85.1.

## Discussion

Three insights emerge. First, **the bottleneck is semantic geometry, not compilation**: 10 of 12 non-compliant baseline cells built an STL, and the complex task produced an inverted-volume/duplicate-body CSG failure that no syntax check could catch. Deterministic mesh and probe validation is therefore not an optional evaluator but the epistemic foundation of any LLM-CAD claim.

Second, **model and kernel rankings are task-dependent**. GLM was weaker on varied simple tasks (10/21) but matched or exceeded DeepSeek on a fully coordinate-specified complex bearing block (7/7 vs. 6/7) and solved more Organic cells than expected; conversely, kernels showed clear discipline specialisation (FreeCAD in mechanics/electronics, xyzcadrs/fuzzyometry in organic geometry, OpenSCAD strong in CSG gears but costly for many-sphere booleans). Reporting a single universal winner would be misleading; the right unit is the model–kernel–task triple.

Third, **measurement discipline changes conclusions**. Token-budget truncation, cheatsheet errors, mesh tessellation seams and helper-process RSS anomalies materially affected raw metrics (e.g., FreeCAD's 4 MB RSS in D1; OCC sphere-seam degenerate triangles; marching-cubes slivers). Transparent repair flags, sensitivity analyses and keeping negative runs preserved the rankings and made claims defensible.

---

## Conclusion

Reliable machine-generatable hardware requires a **verification-driven loop**: machine-checkable specifications with probes; semantically tested, versioned kernel cheatsheets; sufficient reasoning token budgets; a deterministic build/mesh/probe validator; limited targeted repair; and human slicing/physical/licence review for OSHW readiness. Under this protocol, open-weight LLMs can produce specification-compliant parts across seven very different CAD kernels, and complex engineering parts (bearing block, finned enclosure, organic handle, stepped spur gear) are handled by all kernels when authored correctly. The decisive remaining gaps are physical print validation, real OSHW tolerances/assemblies, larger powered replications, and formal metrology — not the availability of CAD kernels.

---

## Methods (summary)

**Models and prompts.** Local OpenAI-compatible endpoint; GLM-5.3-Flash (non-reasoning) and DeepSeek-V4.1-Flash (reasoning); temperature 0.2; max_tokens 8192 (E1 initial) then 32768 (rescued cells and subsequent experiments); sentinel file format; role prompts in `agents/roles/`, verified cheatsheets in `tools/cheatsheets/`.

**Deterministic validation.** `experiments/validate.py`/`complex_benchmark.validate`: exit code 0 + STL; trimesh watertightness/winding; single connected component; bounding-box tolerance ±1.5 mm; volume ±5–10%; 10–33 hand-specified solid/void probes; overhang area fraction ≤30% and wall thickness ≥1 mm (proxy for FDM printability); deterministic repeatibility; parametric variant build. Mesh cleanup removes degenerate/duplicate triangles, sub-0.1% sliver components, non-manifold fins, and fills small boundary loops, recording every repair flag.

**Scoring.** 100 points: accuracy 40 (20×probe accuracy + 10×bbox + 10×volume), build time 15 (relative to fastest), RAM 10, parametricity 15 (7 partial), code effort 10 (fewer LOC better), mesh robustness 10 (4 watertight+single body, 3 deterministic, 3 raw-clean). Organic smoothness reported separately as fraction of face-adjacency angles >45°.

**Figures and reproducibility.** `publication/figures/` contains STL-rendered comparison sheets with fixed cameras per workpiece (VTK/Xvfb) and score matrices; all code, prompts, responses, build logs, raw JSONL results and analysis scripts are in the repository (`experiments/`, `docs/`, `publication/`). E11: `experiments/complex_benchmark.py`; E12: `experiments/run_complex_llm.py`; E16: `experiments/ambitious_benchmark.py`; statistics in `experiments/analyze_*.py`.

**Limitations.** Small samples (42 baseline cells; 7 cells/model on complex tasks; one task per discipline); hand-chosen probes; proxy printability without slicer or physical printing; synthetic tasks; single temperature; seven kernels, one version each. Claims are directional and task-bounded, not universal.

---

## References (verified project bibliography)

1. Zhang, L. et al. Large Language Models for Computer-Aided Design: A Survey. *ACM Computing Surveys* (2025). arXiv:2505.08137. DOI: 10.1145/3787499.
2. Alrashedy, K. et al. Generating CAD Code with Vision-Language Models for 3D Designs. *ICLR* (2024). arXiv:2410.05340.
3. Xie, H. & Ju, F. Text-to-CadQuery: Automating CAD Model Generation from Text with Scalable Large Language Models. *IEEE T-ASE* (2025). arXiv:2505.06507.
4. Doris, A. C. et al. CAD-Coder: An Open-Source Vision-Language Model for Computer-Aided Design Code Generation. *ASME IDETC/CIE* (2025). arXiv:2505.14646.
5. Rukhovich, D. et al. CAD-Recode: Reverse Engineering CAD Code from Point Clouds. *ICCV* (2025). arXiv:2412.14042.
6. Khan, M. S. et al. Text2CAD: Generating Sequential CAD Models from Beginner-to-Expert Level Text Prompts. arXiv:2409.17106 (2024).
7. Mallis, D. et al. CAD-Assistant: Tool-Augmented VLLMs as Generic CAD Task Solvers. *ICCV* (2025). arXiv:2412.13810.
8. Wu, Y. et al. IterCAD: Iterative Program Repair for CAD Code Generation from Orthographic Views. *ACM MM* (2026). arXiv:2608.24020.
9. Madaan, A. et al. Self-Refine: Iterative Refinement with Self-Feedback. *NeurIPS* (2023). arXiv:2303.17651.
10. Chen, X. et al. Teaching Large Language Models to Self-Debug. *ICLR* (2023). arXiv:2304.05128.
11. Hong, S. et al. MetaGPT: Meta Programming for A Multi-Agent Collaborative Framework. *ICLR* (2023). arXiv:2308.00352.
12. Fudos, I. et al. A Characterization of 3D Printability. *Computer-Aided Design and Applications* (2020). arXiv:2010.12930.
13. Bonvoisin, J. et al. Standardisation of practices in Open Source Hardware. *Journal of Open Hardware* 4(1):2 (2020). arXiv:2004.07143.
14. Open Source Hardware Association. Open Source Hardware Definition. https://oshwa.org/definition/.
15. OpenSCAD 2021.01; CadQuery 2.8.0; build123d 0.15.0; FreeCAD 1.1.3; SolidCraft 0.68.0; xyzcadrs 0.4.1; xyzcad 0.7.3; fuzzyometry 0.0.11; trimesh 5.2.5 (software used).
