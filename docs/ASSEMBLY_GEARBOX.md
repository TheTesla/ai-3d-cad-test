# E17-A3 — Baugruppe zweistufiges schrägverzahntes Getriebe (23 Teile)

**[EIGENE ERKENNTNIS]** Vollständige Baugruppe eines zweistufigen, schrägverzahnten
Stirnradgetriebes mit fester Übersetzung: 23 Teile (Gehäuse, Deckel, 3 Wellen, 4 echte
Evolventen-Schrägzahnräder, 6 Lager, 8 Schrauben), parametrischer Verzahnungsgeometrie,
Übersetzungskette, Kollisionsprüfung über 12 Drehphasen und Renderings
(`experiments/asm_gearbox.py`, `experiments/render_gearbox.py`, Abb.
`publication/figures/fig_e17_gearbox.png`).

![E17 zweistufiges schrägverzahntes Getriebe](../publication/figures/fig_e17_gearbox.png)

## Verzahnungsauslegung
Normalmodul m_n = 2 mm, Schrägungswinkel β = 15°, Normaleingriffswinkel α_n = 20°;
Stirnmodul m_t = m_n/cos β = 2,0706 mm, Stirneingriffswinkel α_t = atan(tan α_n/cos β) = 20,65°.
Die Zahnprofile entstehen exakt aus der Evolventengleichung (φ(r) = ψ_p + inv α_t − inv α_r,
α_r = acos(r_b/r)); die Schrägverzahnung ist eine lineare Rotation des Querschnitts über die
Breite (konstante Steigung, Ganghöhe H = π·d/tan β), als 5-Sektionen-Loft mit <0,01 mm
Sehnenfehler umgesetzt. Paarungen haben entgegengesetzte Hand (rechts/links).

| Stufe | z1 | z2 | d1 mm | d2 mm | Achsabstand a mm | i | Kopfhöhe | Breiten b mm | εα | εβ | ε_tot |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|
| 1 | 17 | 35 | 35,20 | 72,47 | **53,834** | 2,059 | m_n = 2 | 16 / 14 | 1,53 | 0,577 | **2,107** |
| 2 | 19 | 47 | 39,34 | 97,32 | **68,328** | 2,474 | m_n = 2 | 18 / 14 | 1,568 | 0,577 | **2,145** |
| gesamt |  |  |  |  |  | **5,0929** |  |  |  |  |  |

Backlash: 0,08 mm je Rad (Zahndicke reduziert) → Gesamtspiel 0,16 mm. Fußeingriff α_f = 1,25·m_n.
Kinematik: θ_zwischen = −θ_ein·17/35; θ_aus = θ_ein·(17·19)/(35·47) = θ_ein/5,0929.

## Stückliste (BOM, 23 Positionen)
| Pos | Teil | Werkstoff | Menge | Einzelvolumen mm³ | Masse g gesamt | Beschreibung |
|---:|---|---|---:|---:|---:|---|
| 1 | gehaeuse | Alu | 1 | 936 058 | 2 527,4 | 218×90×125, Wand 10/Boden 12, 6 Lagerbohrungen Ø19, 8 Gewinde M5 |
| 2 | deckel | Alu | 1 | 116 621 | 314,9 | 218×90×6, 8 Durchgangsbohrungen Ø5,4 |
| 3–5 | welle_eingang/_zwischen/_ausgang | Stahl | 3 | 8 165 | 192,2 | Ø10×104, Achsen bei x=0 / 53,834 / 122,162, z=60 |
| 6 | zahnrad_z17 | Stahl | 1 | 13 728 | 107,8 | rechts, b=16, y=−14, Bohrung Ø10,2 |
| 7 | zahnrad_z35 | Stahl | 1 | 55 832 | 438,3 | links, b=14, y=−15 |
| 8 | zahnrad_z19 | Stahl | 1 | 19 756 | 155,1 | rechts, b=18, y=17 |
| 9 | zahnrad_z47 | Stahl | 1 | 101 884 | 799,8 | links, b=14, y=15 |
| 10–15 | lager (6×) | Stahl | 6 | 1 680 | 79,2 | Ring Ø18,6/10,4×9 (vereinfachte Wälzlagerdarstellung) |
| 16–23 | schraube M5×18 | Stahl | 8 | 547 | 34,4 | Zylinderschraube mit Kopf Ø8,4×3,5, Deckel auf Gewinde im Gehäuse |
|  | **Summe** |  | **23** | **1 282 831** | **4 649** |  |

## Kollisions- und Funktionsprüfung
- **12 Drehphasen** (θ_ein = 0°, 30°, … 330°) wurden komplett assembliert; **alle 23 Teile je
  Phase paarweise per exaktem Booleschem Schnitt** geprüft: **0 Interferenzen**. Für die beiden
  Zahnradpaare gilt eine Kontakttoleranz von 0,6 mm³ (gemessene Restüberlappung aus
  Polygonfacettierung des Evolventenprofils ≤ **0,30 mm³**, das entspricht <0,004 mm
  Flankeneindringung über 14–16 mm Breite); alle übrigen Paare: 0,00 mm³ (Toleranz 0,05 mm³).
- **Übersetzung** in allen Phasen geprüft: θ_aus = θ_ein/5,0929.
- **Eingriffsverhältnisse** (analytisch): ε_tot Stufe 1 = 2,107, Stufe 2 = 2,145 — beide > 2.
- **Spiele**: Welle/Lager 0,2 mm radial, Lager/Gehäuse 0,2 mm, Zahnradbohrung/Welle 0,1 mm,
  Gehäuse/Deckel Fügekontakt, Schrauben 0,1–0,2 mm.

## Dateien
`experiments/asm_gearbox.py` (`build|validate|export`), `experiments/results/asm_gearbox.json`,
`experiments/render_gearbox.py` → `publication/figures/fig_e17_gearbox.png`,
OSHW-Paket `hardware/getriebe_fest/`.

## Grenzen
- Zahnräder sind press-fit auf den Wellen modelliert; Passfedern/Nuten sind nicht modelliert
  (in der BOM als Fügeverbindung dokumentiert).
- Wälzlager sind als Ringe vereinfacht (keine Wälzkörper/Käfig); keine Schmierung/Dichtungen.
- Keine Festigkeits-/Lebensdauerrechnung (ISO 6336 nicht angewandt); ε-Werte und Geometrie sind
  deterministisch geprüft.
- Der 5-Sektionen-Loft ersetzt die exakte Helixfläche mit <0,01 mm Sehnenfehler.

## Parametrik
- Parameterquelle: `DEFAULTS`/`PARAMS` in `experiments/asm_gearbox.py`; Überschreiben per Umgebungs-JSON
  `ASM_GEARBOX_PARAMS`, eigene Run-/Ergebnisnamen per `ASM_VARIANT_SUFFIX`; `constraints()` prüft den
  Parametersatz vor dem Build; Teilquellen, Posen, Kinematik und Kennzahlen werden aus den
  Parametern erzeugt.
- Variantenbeispiele (neu gebaut und interferenzgeprüft): `docs/E19_PARAM_VARIANTS.md`.
