# E1 Schwellen-Sensitivität (nur bestehende Daten)

**[EIGENE ERKENNTNIS]** spec_ok aller 42 Primärzellen unter variierten Toleranzen (Volumen, Bbox, Probe-Acc); Wasserfestigkeit und 1 Körper bleiben Pflicht. Zeigt, wie stark die Binärklassifikation von Schwellen abhängt.

| Regel | GLM spec_ok | DeepSeek spec_ok | gesamt |
|---|---|---|---|
| Baseline (V±10%, B±1,5, Probes 100%) | 10/21 | 20/21 | 30/42 |
| Volumen ±5% | 6/21 | 13/21 | 19/42 |
| Volumen ±15% | 10/21 | 20/21 | 30/42 |
| Bbox ±1,0 mm | 10/21 | 20/21 | 30/42 |
| Bbox ±2,5 mm | 10/21 | 20/21 | 30/42 |
| Probes ≥0,90 | 14/21 | 21/21 | 35/42 |
| Probes ≥0,80 | 16/21 | 21/21 | 37/42 |

## Einordnung

**[EIGENE ERKENNTNIS]** Die Modellrichtung (DeepSeek > GLM) bleibt unter allen Schwellen stabil; die absolute Quote verschiebt sich mit Probes/Bbox-/Volumentoleranz. Grenzfälle mit 21/22 Probes und 0,0 mm Bbox-Fehler erklären die Probe-Sensitivität; Probe-Acc als Kontinuum ist neben der Binärmetrik nötig.
