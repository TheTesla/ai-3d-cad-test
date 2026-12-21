# E17-A1 — Baugruppe Parallel-Schraubstock (13 Teile)

**[EIGENE ERKENNTNIS]** Vollständige, parametrische Baugruppe eines Parallel-Schraubstocks mit
13 Einzelteilen, definierten Passungen/Spielen, kinematischer Bewegung (Spindel TR16×4 → bewegliche
Backe) und deterministischer Kollisionsprüfung in drei Zuständen. Alle Teile wurden als exakte
CadQuery-B-Rep-Modelle erzeugt (`experiments/asm_vise.py`), per Booleschem Schnitt (manifold3d)
auf Interferenz geprüft (`experiments/assembly_engine.py`) und gerendert
(`experiments/render_vise.py`, Abb. `publication/figures/fig_e17_vise.png`).

![E17 Schraubstock — drei Zustände und Explosionsdarstellung](../publication/figures/fig_e17_vise.png)

## Aufbau und Funktion
- **Grundkörper** (Grauguss/PLA): Grundplatte 170×90×14 mm, feste Backe 25×90×84 mm, hinteres
  Spindelschutzrohr Ø32/27 mm (nimmt die Spindelspitze bei geschlossenem Schraubstock auf),
  Muttertasche Ø30,3 mm, 2 Führungsbohrungen Ø14 mm, 4 Befestigungsbohrungen Ø9 mm.
- **Bewegliche Backe** (26×90×69,8 mm): gleitet auf 2 Führungsstangen Ø14 mm (Bohrungen Ø14,3 mm,
  0,15 mm Radialspiel), Spindelbohrung Ø17 mm (0,5 mm Spiel), 2 Gewindebohrungen M6.
- **Spindel** TR16×4 (Steigung 4 mm/Umdrehung): Schaft Ø16×139 mm, Bund Ø25,6×8 mm (Axiallager
  an der beweglichen Backe, 0,4 mm Axialspiel), Handgriffbohrung Ø10,5 mm; Gewinde geometrisch
  als Passzylinder modelliert (Umschlingung analytisch geprüft).
- **Mutter** (Bronze) in der festen Backe: Ø30×16 mm, Kernbohrung Ø16,2 mm → 4 Gewindegänge
  (16 mm) Umschlingung in jedem Zustand.
- **Handgriff** Ø10×150 mm mit Endknäufen Ø15 mm; **2 Führungsstangen** Ø14×140 mm;
  **2 Spannbacken** 6×84×40 mm mit V-Nuten, Bohrungsfreiraum Ø17 mm für die Spindel und
  2 Senkbohrungen je Backe; **4 Zylinderschrauben M6×13,5**.

## Stückliste (BOM)
| Pos | Teil | Werkstoff | Menge | Volumen mm³ | Masse g | Beschreibung |
|---:|---|---|---:|---:|---:|---|
| 1 | grundkoerper | Grauguss / PLA | 1 | 361 526 | 448,3 | Grundplatte, feste Backe, Spindelschutzrohr, Muttertasche, Bohrungen |
| 2 | bewegliche_backe | Grauguss / PLA | 1 | 148 162 | 183,7 | Gleitbacke mit Führungs- und Spindelbohrung |
| 3 | mutter | Bronze | 1 | 8 009 | 70,5 | Gewindemutter TR16×4 |
| 4 | spindel | Stahl | 1 | 29 147 | 228,8 | Trapezgewindespindel mit Bund und Handgriffbohrung |
| 5 | handgriff | Stahl | 1 | 13 543 | 106,3 | Handgriff mit Endknäufen |
| 6 | fuehrungsstange_1 | Stahl | 1 | 21 542 | 169,1 | Führungsstange Ø14×140 |
| 7 | fuehrungsstange_2 | Stahl | 1 | 21 542 | 169,1 | Führungsstange Ø14×140 |
| 8 | backe_fest | Stahl | 1 | 17 482 | 137,2 | Spannbacke mit V-Nuten und Senkbohrungen |
| 9 | backe_bew | Stahl | 1 | 17 482 | 137,2 | Spannbacke mit V-Nuten und Senkbohrungen |
| 10–13 | schraube_f1/f2/m1/m2 | Stahl | 4 | 734 | 5,8 | Zylinderschraube M6 (Kopf Ø10,6×4) |
|  | **Summe** |  | **13** | **641 372** | **1 673,4** |  |

## Kinematik und Zustände
Spindeldrehwinkel θ = 360°·s/4; Öffnung s = Abstand der Spannbacken-Klemmflächen (0…60 mm).
Die Spindel ist axial in der beweglichen Backe gelagert und dreht in der Mutter der festen Backe
(Gewinde selbsthemmend); die bewegliche Backe wird mit ihrer gesamten Baugruppe (Backe, Spannbacke,
2 Schrauben, Spindel, Handgriff) um s verschoben.

| Zustand | s mm | Spindelwinkel ° | Umdrehungen | Gewindeumschlingung mm | Stangenführung mm | Spindelspitze x mm |
|---|---:|---:|---:|---:|---:|---:|
| Geschlossen | 0 | 0 | 0 | 16,0 | 26,0 | −182 (im Schutzrohr) |
| Halb offen | 30 | 2 700 | 7,5 | 16,0 | 26,0 | −152 |
| Offen | 60 | 5 400 | 15,0 | 16,0 | 26,0 | −122 |

**[EIGENE ERKENNTNIS] Kollisionsprüfung:** In allen drei Zuständen wurde jedes der 13 Teile mit
jedem anderen per exaktem Booleschem Schnitt (manifold3d) geprüft — **0 Interferenzen**
(Schwellwert 0,05 mm³; erlaubte Fügekontakte: Backen/Spannbacken, Führungsstangen/Grundkörper).
Freigänge: bewegliche Backe über Bett 0,2 mm, Führungsstangen 0,15 mm radial, Spindel in
beweglicher Backe 0,5 mm, Spindel in Mutter 0,1 mm, Bund axial 0,4 mm, Schrauben in
Senkbohrungen 0,2 mm. Die Variante mit 13 Teilen hat ein Baugruppen-Bbox von 235×150×84 mm.

## Auslegung (überschlägig, `[ANNAHME]` Mechanik)
- Gewinde TR16×4, Flankendurchmesser d₂ = 14 mm: Steigungswinkel φ = atan(4/(π·14)) = **5,20°**;
  Reibwinkel ρ = atan(μ) = **6,84°** bei μ = 0,12 (Stahl/Bronze geschmiert) → **selbsthemmend**
  (φ < ρ).
- Wirkungsgrad η = tan φ / tan(φ+ρ) = **0,426**; Handkraftmoment T = 10 N·m → rechnerische
  Spannkraft F ≈ 2π·T·η / P = **6,7 kN** (Formel für eingängige Gewindespindel).
- Festigkeit (Überschlag, nicht Teil der Geometrieprüfung): Grundkörper und Backen sind für
  PLA-Version mit 50 % Füllung dimensioniert; Stahlversion trägt 6,7 kN mit Reserve.

## Dateien
- Teilequellen/Regenerierung: `experiments/asm_vise.py` (`build|validate|export|all`), lokale
  Builds unter `experiments/asm_runs/vise/<teil>/part.py` + `out.stl`.
- Validierung: `experiments/results/asm_vise.json`.
- Rendering: `experiments/render_vise.py` → `publication/figures/fig_e17_vise.png`.
- OSHW-Paket: `hardware/schraubstock/` (BOM, Quellen, Lizenz CERN-OHL-S-2.0, Aufbauanleitung).

## Grenzen
- Gewinde (TR16×4) ist geometrisch als Rundzylinder mit 0,1 mm Spiel modelliert; die
  Gewindesteigung geht über die Kinematik/Umschlingung analytisch ein, nicht als Helixfläche.
- Keine Krafteinwirkung/Toleranzanalyse (FEA); Festigkeiten sind Überschlagsrechnungen `[ANNAHME]`.
- Fügekontakte Backe/Spannbacke und Stange/Grundkörper sind als Press-/Schraubkontakt definiert und
  von der Interferenzprüfung ausgenommen.

## Parametrik
- Parameterquelle: `DEFAULTS`/`PARAMS` in `experiments/asm_vise.py`; Überschreiben per Umgebungs-JSON
  `ASM_VISE_PARAMS`, eigene Run-/Ergebnisnamen per `ASM_VARIANT_SUFFIX`; `constraints()` prüft den
  Parametersatz vor dem Build; Teilquellen, Posen, Kinematik und Kennzahlen werden aus den
  Parametern erzeugt.
- Variantenbeispiele (neu gebaut und interferenzgeprüft): `docs/E19_PARAM_VARIANTS.md`.
