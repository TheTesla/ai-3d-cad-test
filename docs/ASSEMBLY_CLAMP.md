# E17-A2 — Baugruppe Schraubzwinge (F-Klemme, 8 Mechanismusteile)

**[EIGENE ERKENNTNIS]** Parametrische Baugruppe einer Schraubzwinge (F-Klemme) mit 8
Mechanismusteilen und 2 Prüf-Werkstücken, exakter Kinematik (Rastloch + Spindel TR12×3),
deterministischer Kollisionsprüfung per Booleschem Schnitt und Renderings
(`experiments/asm_clamp.py`, `experiments/render_clamp.py`, Abb.
`publication/figures/fig_e17_clamp.png`).

![E17 Schraubzwinge — zwei Klemmfälle, Maximalöffnung, Explosion](../publication/figures/fig_e17_clamp.png)

## Aufbau und Funktion
- **Schiene** 300×25×8 mm (Stahl) mit 12 Rastlöchern Ø7 mm, Teilung 20 mm (x = 50 + 20k, k=0…11).
- **Festbügel** 22×28×136 mm mit Verstärkungsrippe; feste Druckplatte Ø26×6 mm bei z=80 mm.
- **Gleitbügel**: Hülse 30×28×24 mm mit Schienenslot (0,25 mm Spiel), Riser 14×26×92 mm,
  Spindelboss Ø28×28 mm mit Gewindebohrung TR12 (Bohrung Ø12,3 mm), Raststiftbohrung Ø6,2 mm.
- **Spindel** TR12×3 (Steigung 3 mm/Umdrehung): Kugelkopf Ø10,4 mm, Schaft Ø12×110 mm,
  Kopf Ø20×12 mm, Handgriffbohrung Ø8,4 mm.
- **Handgriff** Ø8×110 mm mit Endknäufen Ø13 mm; **Druckplatte** Ø26×8 mm mit Kugelpfanne
  Ø10,8 mm (Schwenkausgleich, 0,2 mm Spiel zum Kugelkopf); **Raststift** Ø6×25 mm mit Kopf Ø12 mm.

## Stückliste (BOM)
| Pos | Teil | Werkstoff | Menge | Volumen mm³ | Masse g |
|---:|---|---|---:|---:|---:|
| 1 | schiene | Stahl | 1 | 56 307 | 442,0 |
| 2 | festbuegel | Stahl | 1 | 83 776 | 657,6 |
| 3 | gleitbuegel | Stahl | 1 | 52 311 | 410,6 |
| 4 | spindel | Stahl | 1 | 14 220 | 111,6 |
| 5 | handgriff | Stahl | 1 | 6 846 | 53,7 |
| 6 | druckplatte | Stahl | 1 | 3 917 | 30,7 |
| 7 | backe_fest | Stahl | 1 | 3 184 | 25,0 |
| 8 | steckstift | Stahl | 1 | 1 159 | 9,1 |
|  | **Summe Baugruppe** |  | **8** | **221 719** | **1 740,3** |
| T1/T2 | werkstueck_30 / _80 (Prüfteile, Alu) | Alu | – | 60 000 / 160 000 | – |

## Kinematik: Grobverstellung + Feinspannung
Der Gleitbügel wird entlang der Schiene geschoben; der Raststift rastet in eines der Löcher
x_pin = X_slide + 8 = 50 + 20k → X_slide = 42 + 20k. Die Spindel wird durch den Boss gedreht und
verschiebt die Druckplatte stufenlos um s (Öffnung zwischen den Klemmflächen bei x = 28 mm und
x = 28 + s). Gültigkeitsbereich je Raststellung: s ∈ [max(0, X_slide − 118), X_slide − 36] →
lückenlose Überdeckung von 0 bis 206 mm.

| Zustand | Öffnung s mm | Gleitbügel X mm | Raststift x mm (Loch k) | Spindelwinkel ° | Umschlingung mm |
|---|---:|---:|---:|---:|---:|
| Werkstück 30 mm | 30 | 82 | 90 (k=2) | 3 600 (10 U) | 28,0 |
| Werkstück 80 mm | 80 | 122 | 130 (k=4) | 9 600 (26,67 U) | 28,0 |
| Maximal offen | 200 | 242 | 250 (k=10) | 24 000 (66,67 U) | 28,0 |

**[EIGENE ERKENNTNIS] Kollisionsprüfung:** Exakter Boolescher Schnitt aller Teilepaare in allen
drei Zuständen (inkl. Prüf-Werkstück): **0 Interferenzen** (Schwelle 0,05 mm³). Freigänge:
Schienenslot 0,25 mm rundum, Stift 0,1 mm in der Hülse / 0,5 mm im Schienenloch, Spindel im Boss
0,15 mm radial, Kugel 0,2 mm in der Pfanne, Handgriff 0,2 mm in der Spindelbohrung. Erlaubte
Fügekontakte: Schiene/Festbügel, feste Backe/Festbügel, Werkstück/Backen.

## Auslegung (überschlägig, `[ANNAHME]` Mechanik)
- Schiene als Zugstab (Klemmkraft F = 2 000 N): σ = F/(25·8) = **10,0 MPa** (S235: unkritisch).
- Festbügel als Kragarm (Kraftangriff z = 80 mm): σ_b = F·80 / (28·22²/6) = **70,8 MPa**
  (< 235 MPa, Sicherheit 3,3), Durchbiegung f = F·L³/(3EI) ≈ **0,065 mm**.
- Spindel TR12×3 (d₂ = 10,5 mm): Steigungswinkel **5,20°** < Reibwinkel **6,84°** (μ = 0,12) →
  **selbsthemmend**; η = **0,426**; Handmoment 4 N·m → Spannkraft ≈ **3,6 kN** (rechnerisch).

## Dateien
`experiments/asm_clamp.py` (build/validate/export), `experiments/results/asm_clamp.json`,
`experiments/render_clamp.py` → `publication/figures/fig_e17_clamp.png`,
OSHW-Paket `hardware/schraubzwinge/`.

## Grenzen
- Gewinde als Passzylinder (Spiel 0,15 mm), Steigung analytisch; keine Helix-Geometrie.
- Keine FEA/Toleranzketten; Festigkeiten sind Überschlagsrechnungen `[ANNAHME]`.
- Der Raststift ist im Modell gerade eingesteckt; eine Federsicherung ist nicht modelliert.

## Parametrik
- Parameterquelle: `DEFAULTS`/`PARAMS` in `experiments/asm_clamp.py`; Überschreiben per Umgebungs-JSON
  `ASM_CLAMP_PARAMS`, eigene Run-/Ergebnisnamen per `ASM_VARIANT_SUFFIX`; `constraints()` prüft den
  Parametersatz vor dem Build; Teilquellen, Posen, Kinematik und Kennzahlen werden aus den
  Parametern erzeugt.
- Variantenbeispiele (neu gebaut und interferenzgeprüft): `docs/E19_PARAM_VARIANTS.md`.
