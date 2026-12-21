# E17 — Baugruppenfähigkeit der 7 CAD-Tools (verifizierte Tests)

**[EIGENE ERKENNTNIS]** Minimaltest je Tool (zwei Teile, Platzierung, Export) und Inventar der
Assembly-/Constraint-/Gelenk-API, ausgeführt in `experiments/e17_tool_assembly.py`
(Rohdaten: `experiments/results/e17_tool_assembly.json`, Testartefakte unter
`experiments/asm_runs/_tooltest/`). Alle Tests liefen deterministisch in einer CPU-Session
(`gpu run -g 0`).

| Tool | Mehrteil-Dokument | Platzierung | Export | Constraints/Mates | Gelenke/Kinematik | BOM | Testergebnis |
|---|---|---|---|---|---|---|---|
| **FreeCAD** | Part::Feature-Objekte, App::Link | `Placement` (T+Rotation), Link-Placement | FCStd (3 885 B), STEP | Assembly-Workbench (GUI; headless nicht getestet) | Assembly-WB/Joints (GUI) | manuell/Spreadsheet | **OK**: Dokument mit 2 Teilen + Link gespeichert |
| **CadQuery** | `cq.Assembly` | `loc=cq.Location(...)` | STEP (33 167 B) | `Assembly.constrain()`/`solve()` vorhanden | über Constraints | Namen/Farben je Teil | **OK**: Assembly mit Namen/Farben, STEP |
| **build123d** | `Compound(children=[...])` | `Pos()/Rot()/Location` | STEP (32 430 B) | kein eigenes Assembly-Modul in 0.15.0 (nur Placement) | nein (nur eigene Kinematik) | manuell | **OK**: Compound + STEP |
| **SolidCraft** | Komponenten/Bodies | Positionen bei Primitiven, Components | STL + STEP (16 613 B) | `assembly.constraint.create` (mate/flush/concentric/…) | `joint.create` (revolute/slider/…), `joint.gear`, `motion.simulate` | `assembly.bom` | **OK**: 2-Body-Session, STEP; Gelenk-API inventarisiert (nicht dynamisch ausgeführt) |
| **OpenSCAD** | `import()` mehrerer STLs | `translate()`/`rotate()` | STL (2 Körper) | nein | nein | nein | **OK**: Platzierung per Import, sonst keine Baugruppenfunktionen |
| **xyzcadrs** | nein (ein Feld → ein STL) | nein | STL | nein | nein | nein | **EINGESCHRÄNKT**: zwei getrennte Boxen im selben Feld → nur **eine** Box gerendert (1 Körper, andere fehlt); Teile nur als getrennte Felder/Dateien |
| **Eigenes Layer** (`assembly_engine.py`) | Teile-Registry (CadQuery-B-Rep) | T/R je Zustand | STL (gestellt), JSON, BOM | Zustandsmodell + Kinematik-Funktionen | analytische Kinematik (Zahnradphasen, Verfahrwege) | aus Teile-Registry | **OK**: Träger aller E17-Baugruppen (interferenzgeprüft, gerendert) |

## Einordnung
- **FreeCAD** ist das einzige Tool mit vollständigem, auch headless nutzbarem Baukasten aus
  Teilobjekten, Platzierungen/Links und (GUI-seitig) Mates/Joints; zusammen mit dem eigenen
  Prüf-Layer wurde es hier für die Platzierungslogik der Baugruppen genutzt (äquivalent zu
  Placement-Transformationen).
- **CadQuery** und **build123d** beherrschen Mehrteil-Dokumente und STEP-Export gut; CadQuery
  bringt zusätzlich eine Constraint-API im Assembly-Objekt mit, build123d 0.15 nur Platzierungen.
- **SolidCraft** hat die reichste Mechanik-API (`joint.create`, `joint.gear`,
  `assembly.constraint.create`, `motion.simulate`, `assembly.bom`) — hier nur inventarisiert,
  nicht als Ganzes ausgeführt.
- **OpenSCAD** kann nur STLs importieren und starr platzieren (keine Constraints/Kinematik/BOM).
- **xyzcadrs** ist ein Einzelkörper-Feldrenderer: getrennte Komponenten in einem Feld werden
  nicht zuverlässig gerendert (im Test fehlte die zweite Box) — für Baugruppen ungeeignet.
- **Lehre für den Benchmark:** Baugruppen brauchen eine Ebene über den Kerneln (Platzierung,
  Zustände, Interferenz, Kinematik). Diese Rolle erfüllt hier `assembly_engine.py`; die
  Geometrie der Teile bleibt exakte B-Rep-Erzeugung (CadQuery), die Prüfung ist deterministisch.
