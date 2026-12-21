# E19 — Parametrische Varianten der E17-Baugruppen (Ein-Quelle-Parameter verifiziert)

**[EIGENE ERKENNTNIS]** Nach der Refaktorierung aller fünf Baugruppen-Module auf eine
Parameterquelle (`DEFAULTS`/`PARAMS` + Umgebungs-JSON `ASM_<MECH>_PARAMS`, Varianten-Suffix
`ASM_VARIANT_SUFFIX`) wurde je Baugruppe eine alternative Auslegung vollständig neu gebaut,
per exaktem Booleschem Schnitt (manifold3d) geprüft und mit den erwarteten Kennzahlen
verglichen. Ausführung: `experiments/e19_param_variants.py` (CPU-Session, `gpu run -g 0`),
Rohdaten: `experiments/results/e19_param_variants.json`. Die Zeitangaben sind Wanduhrzeiten (bereits gebaute Teile werden über den inkrementellen Build wiederverwendet).

| Variante | Baugruppe | Parameteränderung | Teile | Zustände | Interferenzfehler | VALIDATION | Erwartung erfüllt | Zeit |
|---|---|---|---|---|---|---|---|---|
| long | vise_var_long | Schraubstock XL: Grundplatte 200 mm, Öffnung 0…80 mm, Schutzrohr 80 mm, Stangen 170 mm, Spindel 159 mm | 13/13 | 3 | 0 | PASS | ja | 3.2 s |
| p25 | clamp_var_p25 | Schraubzwinge mit 25-mm-Rastteilung (10 Löcher) statt 20 mm (12 Löcher); Zustände auf das neue Raster abgebildet | 10/10 | 3 | 0 | PASS | ja | 17.4 s |
| z2 | shiftbox_var_z2 | Schaltgetriebe mit neuer Zahnradpaarung (17/35, 19/33, 25/27; Summen 52 → Achsabstand 39 mm unverändert) | 25/25 | 6 | 0 | PASS | ja | 44.3 s |
| a200 | cvt_var_a200 | CVT mit Achsabstand 200 mm (statt 180 mm), Nennradius 44 mm, Stellungen r1 = 34/44/54 mm | 12/12 | 3 | 0 | PASS | ja | 30.7 s |
| beta10 | gearbox_var_beta10 | Schrägverzahntes Getriebe mit β = 10° (statt 15°), Breiten B1/B2 = 20 mm, B3/B4 = 18 mm (ε_tot ≥ 2), 6 Drehphasen | 23/23 | 6 | 0 | PASS | ja | 11.6 s |

## Kennzahlen je Variante

### long (vise_var_long)

- Änderung: Schraubstock XL: Grundplatte 200 mm, Öffnung 0…80 mm, Schutzrohr 80 mm, Stangen 170 mm, Spindel 159 mm
- Parameter: `{"BASE_L": 200.0, "X_BASE0": -140.0, "TUBE_L": 80.0, "ROD_L": 170.0, "SPINDLE_LEN": 159.0, "OPENING_MAX": 80.0, "STATES": [0.0, 40.0, 80.0], "MOUNT_DX": [45.0, 180.0]}`
- Teile ok: 13/13, Zustände: 3, BBox: [280.0, 150.0, 84.0] mm, Volumen: 695898.0 mm³
- Erwartung: Öffnung bis 80 mm, Umschlingung ≥ 15 mm, Stangenführung ≥ 20 mm, selbsthemmend → erfüllt
- Ergebnisdatei: `experiments/results/asm_vise_var_long.json`

### p25 (clamp_var_p25)

- Änderung: Schraubzwinge mit 25-mm-Rastteilung (10 Löcher) statt 20 mm (12 Löcher); Zustände auf das neue Raster abgebildet
- Parameter: `{"HOLE_PITCH": 25.0, "N_HOLES": 10, "STATES": [[30.0, 1, "werkstueck_30"], [80.0, 3, "werkstueck_80"], [200.0, 8, null]]}`
- Teile ok: 10/10, Zustände: 3, BBox: [300.0, 110.0, 137.0] mm, Volumen: 282334.8 mm³
- Erwartung: Raststift in Löchern 1/3/8 (Teilung 25 mm), Gewindeumschlingung ≥ 24 mm → erfüllt
- Ergebnisdatei: `experiments/results/asm_clamp_var_p25.json`

### z2 (shiftbox_var_z2)

- Änderung: Schaltgetriebe mit neuer Zahnradpaarung (17/35, 19/33, 25/27; Summen 52 → Achsabstand 39 mm unverändert)
- Parameter: `{"ZA": 17, "ZD": 35, "ZE1": 19, "ZC1": 33, "ZE2": 25, "ZC2": 27}`
- Teile ok: 25/25, Zustände: 6, BBox: [120.0, 130.0, 121.5] mm, Volumen: 929242.1 mm³
- Erwartung: i1 = (35/17)(33/19) = 3.5759, i2 = (35/17)(27/25) = 2.2235 → erfüllt
- Ergebnisdatei: `experiments/results/asm_shiftbox_var_z2.json`

### a200 (cvt_var_a200)

- Änderung: CVT mit Achsabstand 200 mm (statt 180 mm), Nennradius 44 mm, Stellungen r1 = 34/44/54 mm
- Parameter: `{"A": 200.0, "R_NOM": 44.0, "R1_STATES": [34.0, 44.0, 54.0]}`
- Teile ok: 12/12, Zustände: 3, BBox: [330.0, 170.0, 142.0] mm, Volumen: 2254205.7 mm³
- Erwartung: Stellungen r1 = 34/44/54 mm, Riemenlänge in allen Stellungen konstant → erfüllt
- Ergebnisdatei: `experiments/results/asm_cvt_var_a200.json`

### beta10 (gearbox_var_beta10)

- Änderung: Schrägverzahntes Getriebe mit β = 10° (statt 15°), Breiten B1/B2 = 20 mm, B3/B4 = 18 mm (ε_tot ≥ 2), 6 Drehphasen
- Parameter: `{"BETA": 10.0, "B1": 20.0, "B2": 20.0, "B3": 18.0, "B4": 18.0, "N_PHASES": 6}`
- Teile ok: 23/23, Zustände: 6, BBox: [212.8, 104.0, 146.5] mm, Volumen: 1308090.3 mm³
- Erwartung: Übersetzung unverändert i = 5,0929, ε_tot > 2 in beiden Stufen → erfüllt
- Ergebnisdatei: `experiments/results/asm_gearbox_var_beta10.json`

## Einordnung
- Alle Varianten wurden aus derselben parametrischen Quelle erzeugt (kein kopierter Code);
  `constraints()` der jeweiligen Baugruppe akzeptierte die Parametersätze, Build und
  Interferenzprüfung liefen ohne Änderung von `assembly_engine.py`.
- Die Varianten belegen, dass die Baugruppen nicht nur für die dokumentierten
  Nennmaße gelten: Geometrie (Teilequellen), Posen, Kinematik, Kennzahlen und Dokumenttexte
  folgen den Parametern.
- Nicht parametrisiert sind die Zahnrad-Namen im Getriebe (E17-A3, `zahnrad_z17` …);
  die Schräggetriebe-Variante ändert daher β, B1 und die Phasenzahl, nicht die Zähnezahlen.
