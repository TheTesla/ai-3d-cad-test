# E17-A5 — Baugruppe Keilriemen-CVT (12 Teile inkl. zustandsparametrischem Riemen)

**[EIGENE ERKENNTNIS]** Stufenlos variables Keilriemengetriebe mit zwei Kegelscheibenpaaren auf
parallelen Wellen (Achsabstand 180 mm, Achshöhe z=74): je eine feste und eine axial verschiebbare
Kegelscheibe, gemeinsamer Keilriemen konstanter Länge und zwei vereinfachte Druckfedern.
12 Teile, 3 Übersetzungsstellungen, Riemenlänge konstant 623,894 mm, 0 Interferenzen
(`experiments/asm_cvt.py`, `experiments/render_shift_cvt.py`, Abb.
`publication/figures/fig_e17_cvt.png`).

![E17 Keilriemen-CVT — Gesamtansicht und drei Übersetzungsstellungen](../publication/figures/fig_e17_cvt.png)

## Aufbau und Geometrie
- **Kegelscheiben** Ø120 (Alu), Kegel-Halbwinkel α = 12,4° (tan α = 0,22), Kegel von r=32…60 mm,
  Nabe Ø44×10, Bohrung Ø16,4; 4 Stück: Eingang fest (links, Kegel nach +y) / verschiebbar
  (rechts, gespiegelt), Ausgang fest (rechts, gespiegelt) / verschiebbar (links).
- **Wellen** Ø16×156 mit Bund Ø44×6 (Federwiderlager) bei y=±60…66.
- **Keilriemen** 8×3 mm, L_m = 623,894 mm (Mittelwert r1=r2=42 mm), läuft auf Teilkreisradius r;
  die wirksame Spaltweite der Kegel auf dem Teilkreis ist 12 mm (2 mm Spiel je Riemenseite).
  Der Riemen ist pro Zustand ein eigenes parametrisches Teil (Riemen traversiert die Scheiben).
- **Federn** vereinfacht als Ringstapel (6 Tori, ~19,6 mm, Federstahl).
- **Gehäuse** Grundplatte 320×170×12, zwei Lagerwände 10 mm mit 4 Wellenbohrungen Ø16,4.

## Kinematik: Riemenlängengleichung
Zur Eingangs-Teilkreisradius r1 wird r2 aus der offenen Riementrieb-Länge
L = 2·sqrt(a² − (r2−r1)²) + π·(r1+r2) + 2·(r2−r1)·asin((r2−r1)/a)
per Bisektion bestimmt; die Verschiebungen folgen aus der Kegelgeometrie:
Δy = 2·tanα·(r_nom − r) bzw. +/− je Scheibenseite (r_nom=42), die Riemenebene verschiebt sich
dabei nur um y_c = tanα·(r_nom − r) und bleibt zwischen Ein- und Ausgang auf ≤0,15 mm parallel.

| Zustand | r1 mm | r2 mm | Übersetzung i = r2/r1 | Verschiebung Ein/Aus mm | y-Riemenebene mm | Umschlingung kl. Scheibe ° |
|---|---:|---:|---:|---:|---:|---:|
| Untersetzung | 32,0 | 51,338 | **1,604** | +2,20 / +2,05 | 2,20 / 2,05 | 167,7 |
| Mitte | 42,0 | 42,000 | **1,000** | 0 / 0 | 0 / 0 | 180,0 |
| Übersetzung | 50,0 | 33,519 | **0,670** | −1,76 / −1,87 | −1,76 / −1,87 | 169,5 |

Spreizung r2/r1 = 2,39; Drehzahlverhältnis ω_aus/ω_ein = r1/r2 (0,623 … 1,492).
Riemenlänge in allen Zuständen 623,894 mm (Abweichung <0,01 mm).

## Stückliste (BOM)
| Pos | Teil | Werkstoff | Menge | Volumen mm³ | Masse g |
|---:|---|---|---:|---:|---:|
| 1 | gehaeuse | Alu | 1 | 1 476 354 | 3 986,2 |
| 2–3 | wellen | Stahl | 2 | 94 359 | 740,8 |
| 4–7 | kegelscheiben (fest/bewegl. ein/aus) | Alu | 4 | 659 550 | 1 780,8 |
| 8–9 | federn (Ringstapel) | Federstahl | 2 | 7 759 | 9,6 |
| 10 | riemen_r32 (Zustand) | Gummi | 1 | 14 917 | 17,9 |
| 11 | riemen_r42 (Zustand) | Gummi | 1 | 14 968 | 18,0 |
| 12 | riemen_r50 (Zustand) | Gummi | 1 | 14 931 | 17,9 |
|  | **Summe (je Zustand ein Riemen)** |  | **11 aktiv** | **2 252 939** | **6 571** |

## Kollisions- und Funktionsprüfung
- **3 Zustände** komplett assembliert, alle Teilepaare per exaktem Booleschem Schnitt:
  **0 Interferenzen** (Toleranz 0,05 mm³). Riemen zu Scheiben: ≥1,5 mm radial-axialer Freigang
  an allen drei Stellungen; Feder zu Nabe 1 mm axial; Scheibe zu Welle 0,2 mm.
- Analytische Prüfungen je Zustand: Riemenlänge konstant, Riemenebenen-Versatz <0,5 mm
  (tatsächlich ≤0,15 mm), Umschlingungswinkel ≥120° (tatsächlich ≥167,7°), r2 im
  Scheibenbereich 32…60 mm — alle bestanden.
- `[ANNAHME]` Schlupf-, Zugkraft- und Lebensdauerbetrachtung des Keilriemens wurde nicht
  durchgeführt; die Funktion ist geometrisch/kinematisch nachgewiesen.

## Dateien
`experiments/asm_cvt.py`, `experiments/results/asm_cvt.json`,
`experiments/render_shift_cvt.py` → `publication/figures/fig_e17_cvt.png`,
OSHW-Paket `hardware/cvt/`.

## Grenzen
- Verstellmechanik (Stellmotor, Lagerung der beweglichen Scheiben auf Keilwelle) ist nicht
  modelliert; bewegliche Scheiben sitzen mit Bohrung Ø16,4 auf der Welle.
- Federn als Ringstapel vereinfacht, keine Vorspannkraft/Charakteristik.
- Riemen ist je Zustand ein starrer Körper (3 Varianten), kein elastischer Körper.

## Parametrik
- Parameterquelle: `DEFAULTS`/`PARAMS` in `experiments/asm_cvt.py`; Überschreiben per Umgebungs-JSON
  `ASM_CVT_PARAMS`, eigene Run-/Ergebnisnamen per `ASM_VARIANT_SUFFIX`; `constraints()` prüft den
  Parametersatz vor dem Build; Teilquellen, Posen, Kinematik und Kennzahlen werden aus den
  Parametern erzeugt.
- Variantenbeispiele (neu gebaut und interferenzgeprüft): `docs/E19_PARAM_VARIANTS.md`.
