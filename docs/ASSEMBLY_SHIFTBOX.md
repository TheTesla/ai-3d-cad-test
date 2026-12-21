# E17-A4 — Baugruppe Schaltgetriebe (2 Gänge + Leerlauf, 25 Teile)

**[EIGENE ERKENNTNIS]** Funktionsfähiges Constant-Mesh-Schaltgetriebe mit Klauenkupplung:
Antriebs- und Abtriebswelle koaxial (x=0), Vorgelegewelle bei x=39 mm; Schaltmuffe auf der
Abtriebswelle kuppelt wahlweise das Losrad z35 (Gang 1, i=5,078), das Losrad z29 (Gang 2,
i=3,110) oder keins (Leerlauf); Schaltgabel und Schaltstange bewegen die Muffe axial.
25 Teile, 6 geprüfte Zustände (3 Schaltstellungen × 2 Drehphasen), 0 Interferenzen
(`experiments/asm_shift.py`, `experiments/render_shift_cvt.py`, Abb.
`publication/figures/fig_e17_shiftbox.png`).

![E17 Schaltgetriebe — Gesamtansicht, Leerlauf, Gang 1, Gang 2](../publication/figures/fig_e17_shiftbox.png)

## Aufbau und Funktion
- **Antriebswelle** Ø10×62 trägt das Festrad **z15** (m=1,5, b=14), das die Vorgelegewelle über
  **z37** (b=14) antreibt (a = m·(15+37)/2 = **39 mm**).
- **Vorgelegewelle** Ø10×128 trägt fest **z37**, **z17** (E1) und **z23** (E2).
- **Abtriebswelle** Ø10×62 trägt zwei frei laufende Losräder **z35** (Gang 1, Klauenzähne +y) und
  **z29** (Gang 2, Klauenzähne −y), die von z17 bzw. z23 angetrieben werden. Zwischen ihnen sitzt
  die **Klauennabe** Ø18×10 auf der Welle; die **Schaltmuffe** (Ø28/18,4×5) gleitet axial
  (−2,5 mm / 0 / +2,5 mm) und trägt an beiden Stirnseiten 4 Klauenzähne (45° gegen die Radzähne
  versetzt). Im Eingriff überlappen die Klauen 2 mm, im Leerlauf bleibt 1 mm Freigang je Seite.
- **Schaltgabel** umgreift die Ringnut der Muffe radial 12,7–15,0 mm; ihr Stiel führt zur
  **Schaltstange** Ø12 bei (x=0, z=15), die in allen drei Gehäusewänden gelagert ist.
- **Gehäuse** 120×124×100 mit drei Querwänden (vorn/mitte/hinten), 4 Lagerbohrungen Ø19,
  Durchführbohrungen Ø10,6, Schaltstangenbohrung Ø12,6, 6 M5-Gewinden; **Deckel** 120×124×6.
- **4 Wälzlager** (vereinfachte Ringe) in den Außenwänden bei y=±57 mm.

## Stückliste (BOM, 27 Positionen)
| Pos | Teil | Werkstoff | Menge | Volumen mm³ (gesamt) | Masse g |
|---:|---|---|---:|---:|---:|
| 1 | gehaeuse | Alu | 1 | 707 937 | 1 911,4 |
| 2 | deckel | Alu | 1 | 88 456 | 238,8 |
| 3–5 | wellen (eingang/ausgang/vorgelege) | Stahl | 3 | 19 784 | 155,3 |
| 6 | zahnrad_z15 | Stahl | 1 | 4 190 | 32,9 |
| 7 | zahnrad_z37 | Stahl | 1 | 32 293 | 253,5 |
| 8 | zahnrad_z17 | Stahl | 1 | 4 926 | 38,7 |
| 9 | zahnrad_z23 | Stahl | 1 | 9 960 | 78,2 |
| 10 | zahnrad_z35_klauen | Stahl | 1 | 20 732 | 162,7 |
| 11 | zahnrad_z29_klauen | Stahl | 1 | 13 977 | 109,7 |
| 12 | klauenhuelse | Stahl | 1 | 1 774 | 13,9 |
| 13 | klauenhabe | Stahl | 1 | 1 727 | 13,6 |
| 14 | schaltgabel | Stahl | 1 | 1 613 | 12,7 |
| 15 | schaltstange | Stahl | 1 | 14 697 | 115,4 |
| 16–19 | lager (4×) | Stahl | 4 | 6 721 | 52,8 |
| 20–25 | schraube M5×18 | Stahl | 6 | 3 283 | 25,8 |
|  | **Summe** |  | **27** | **932 068** | **3 215** |

## Kinematik und Schaltzustände
Antriebswelle θ_ein; Vorgelege θ_c = −θ_ein·15/37 = −0,4054·θ_ein;
Losrad Gang 1 θ_C1 = θ_c·(−17/35) = +0,1969·θ_ein (i1 = 1/0,1969 = **5,078**);
Losrad Gang 2 θ_C2 = θ_c·(−23/29) = +0,3217·θ_ein (i2 = **3,110**).
Abtrieb wird nur im jeweiligen Gang über die Klauenkupplung mitgenommen.

| Zustand | Muffenposition y mm | wirksame Kupplung | Abtrieb | Geprüfte Phasen |
|---|---:|---|---|---|
| Leerlauf | 24,0 (mittig) | keine (1 mm Luft beidseits) | frei (θ_aus = 0) | θ_ein = 0°, 15° |
| Gang 1 | 21,5 (−2,5) | Klauen z35/Muffe, 2 mm Überdeckung | θ_ein/5,078 | 0°, 15° |
| Gang 2 | 26,5 (+2,5) | Klauen z29/Muffe, 2 mm Überdeckung | θ_ein/3,110 | 0°, 15° |

**[EIGENE ERKENNTNIS] Kollisionsprüfung:** 6 Zustände, alle 25 Teile paarweise per Booleschem
Schnitt: **0 Interferenzen** (Zahnradpaare mit Kontakttoleranz 0,6 mm³ wegen
Profilfacettierung; alle übrigen 0,00 mm³). Freigänge: Muffenbohrung/Nabe 0,2 mm,
Gabel/Nut 0,2 mm radial und 0,2 mm axial, Gabelstiel/Schaltstange 0,1 mm, Muffe/Losrad im
Leerlauf 1 mm, Klaue/Klaue im Eingriff 0,5 mm tangential (45°-Teilung).

## Dateien
`experiments/asm_shift.py`, `experiments/results/asm_shiftbox.json`,
`experiments/render_shift_cvt.py` → `publication/figures/fig_e17_shiftbox.png`,
OSHW-Paket `hardware/schaltgetriebe/`.

## Grenzen
- Geradverzahnung (β=0) für das Schaltgetriebe; Gehäuse vereinfacht ohne Kühlrippen/Ölwanne.
- Klauenzähne als Rechteckklauen modelliert; Losräder sind unverzahnt gelagert (Bohrung Ø10,2),
  Nadellager/Synchronisierung sind nicht modelliert; kein Schaltkraft-/Festigkeitsnachweis.
- Die Figur-Innenansichten zeigen die Schaltstellung primär über die Muffenlage (Zahl in der
  Beschriftung) — die Verdeckung durch die großen Losräder erlaubt keine direkte Sicht auf die
  Klauen (in der Prüfung geometrisch nachgewiesen).

## Parametrik
- Parameterquelle: `DEFAULTS`/`PARAMS` in `experiments/asm_shift.py`; Überschreiben per Umgebungs-JSON
  `ASM_SHIFT_PARAMS`, eigene Run-/Ergebnisnamen per `ASM_VARIANT_SUFFIX`; `constraints()` prüft den
  Parametersatz vor dem Build; Teilquellen, Posen, Kinematik und Kennzahlen werden aus den
  Parametern erzeugt.
- Variantenbeispiele (neu gebaut und interferenzgeprüft): `docs/E19_PARAM_VARIANTS.md`.
