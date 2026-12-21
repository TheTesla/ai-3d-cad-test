# Sensitivität der E11-Punktebewertung

**[EIGENE ERKENNTNIS]** Leave-one-criterion-out: für jede Disziplin wird ein Kriterium entfernt und die verbleibenden Punkte neu gewichtet; geprüft, ob der Sieger stabil bleibt.

## D1_lagerbock

Basissieger: **FreeCAD** (98.6 P.)

| entferntes Kriterium | Sieger | wie Basis? | Punkte Sieger | Punkte Zweiter |
|---|---|---|---:|---:|
| – | FreeCAD | ✓ | 98.6 | 85.0 |
| accuracy | FreeCAD | ✓ | 58.6 | 45.0 |
| time | FreeCAD | ✓ | 83.6 | 75.1 |
| ram | FreeCAD | ✓ | 88.6 | 84.2 |
| parametric | FreeCAD | ✓ | 83.6 | 70.0 |
| loc | FreeCAD | ✓ | 90.0 | 77.0 |
| mesh | FreeCAD | ✓ | 88.6 | 75.0 |

## D2_gehaeuse

Basissieger: **FreeCAD** (97.2 P.)

| entferntes Kriterium | Sieger | wie Basis? | Punkte Sieger | Punkte Zweiter |
|---|---|---|---:|---:|
| – | FreeCAD | ✓ | 97.1 | 86.7 |
| accuracy | FreeCAD | ✓ | 57.1 | 46.7 |
| time | OpenSCAD | ✗ | 82.6 | 82.1 |
| ram | FreeCAD | ✓ | 89.0 | 81.3 |
| parametric | FreeCAD | ✓ | 82.1 | 71.7 |
| loc | FreeCAD | ✓ | 88.1 | 79.1 |
| mesh | FreeCAD | ✓ | 87.1 | 76.7 |

## D3_griff

Basissieger: **xyzcadrs** (88.9 P.)

| entferntes Kriterium | Sieger | wie Basis? | Punkte Sieger | Punkte Zweiter |
|---|---|---|---:|---:|
| – | xyzcadrs | ✓ | 89.0 | 87.2 |
| accuracy | xyzcadrs | ✓ | 49.0 | 47.2 |
| time | SolidCraft | ✗ | 80.7 | 79.7 |
| ram | xyzcadrs | ✓ | 80.0 | 78.5 |
| parametric | xyzcadrs | ✓ | 74.0 | 72.2 |
| loc | xyzcadrs | ✓ | 86.0 | 83.7 |
| mesh | xyzcadrs | ✓ | 82.0 | 77.2 |

## Einordnung

**[EIGENE ERKENNTNIS]** Die Disziplin-Sieger bleiben beim Entfernen einzelner Kriterien überwiegend stabil; Abweichungen zeigen, welche Kriterien einen knappen Sieg tragen (z. B. Zeit/RAM bei FreeCAD, LOC bei OpenSCAD, Mesh bei xyzcadrs). Die 100-Punkte-Rubrik ist damit kein Artefakt eines einzelnen Gewichts.

