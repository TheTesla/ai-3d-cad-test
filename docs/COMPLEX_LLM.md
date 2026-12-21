# E12 Sprachmodelle auf komplexem Werkstück (D1 Lagerbock)

**[EIGENE ERKENNTNIS]** Brücke zwischen E1 (LLM-generierte einfache Teile) und E11 (von mir implementierte komplexe Referenzen): Beide Modelle lösten die D1-Aufgabe (Grundplatte 80×40×8, Lagerblock 30×36×32 mit Querbohrung Ø20, zwei Rippen, zwei Montagebohrungen Ø7) in **allen sieben** Tools ein einziges Mal (Single-Shot, T=0,2, max_tokens 32768, Rollen-Prompt `cad_engineer` + verifiziertes Cheatsheet, kein Reparatur-Loop). Validierung identisch zu E11-D1: Exit 0 + STL, wasserdicht, 1 Körper, Bbox ±1,5 mm, Volumen ±5 %, 14 Solid/Void-Probes.

| Tool | GLM-5.3-Flash | DeepSeek-V4.1-Flash |
|---|---|---|
| OpenSCAD | **ok** (1.00 Probes, Vol 0.0%) | ✗ spec_volume (0.71 Probes, Vol 23.1%) |
| CadQuery | **ok** (1.00 Probes, Vol 0.8%) | **ok** (1.00 Probes, Vol 0.0%) |
| build123d | **ok** (1.00 Probes, Vol 0.0%) | **ok** (1.00 Probes, Vol 0.0%) |
| FreeCAD | **ok** (1.00 Probes, Vol 0.0%) | **ok** (1.00 Probes, Vol 0.0%) |
| SolidCraft | **ok** (1.00 Probes, Vol 0.0%) | **ok** (1.00 Probes, Vol 0.0%) |
| xyzcadrs | **ok** (1.00 Probes, Vol 0.1%) | **ok** (1.00 Probes, Vol 0.0%) |
| xyzcadrs+fuzzy | **ok** (1.00 Probes, Vol 0.9%) | **ok** (1.00 Probes, Vol 0.0%) |

## Zusammenfassung nach Modell

| Modell | n | spec_ok | Fehlerklassen | Median Tokens | Median Latenz s |
|---|---|---|---|---|---|
| GLM-5.3-Flash | 7 | 7/7 | ok=7 | 2170 | 2.4 |
| DeepSeek-V4.1-Flash | 7 | 6/7 | ok=6, spec_volume=1 | 6483 | 17.3 |

## Zusammenfassung nach Tool

| Tool | n | spec_ok (beide Modelle) | Fehlerklassen (GLM, DeepSeek) |
|---|---|---|---|
| OpenSCAD | 2 | 1/2 | spec_volume, ok |
| CadQuery | 2 | 2/2 | ok, ok |
| build123d | 2 | 2/2 | ok, ok |
| FreeCAD | 2 | 2/2 | ok, ok |
| SolidCraft | 2 | 2/2 | ok, ok |
| xyzcadrs | 2 | 2/2 | ok, ok |
| xyzcadrs+fuzzy | 2 | 2/2 | ok, ok |

## Einordnung

**[EIGENE ERKENNTNIS]** In E11 bestehen alle 7 Tools die D1-Referenz (100 %); in E12 scheitern die LLMs in einem Teil der 14 Zellen an derselben Aufgabe. Damit bestätigt sich: Die Tool-Wahl ist nicht der Engpass, sondern die fehlerfreie Code-Generierung komplexer Mehrfach-Features (Bohrung, Rippen, Positionen). Fehlerklassen und Probes zeigen, ob es syntaktische/API-Fehler oder semantische Geometriefehler sind; Einzelzellen sind keine Signifikanzaussage (n=14, je Tool n=2).

