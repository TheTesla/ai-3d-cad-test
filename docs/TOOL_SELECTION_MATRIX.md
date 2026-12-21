# Tool-Auswahlmatrix: welches CAD-Tool ist für welche Aufgabe optimal?

**[EIGENE ERKENNTNIS]** Synthese aus E1 (LLM-generierte einfache Teile), E11 (D1–D3) und E16 (D4–D12), alle sieben Tools (OpenSCAD, CadQuery, build123d, FreeCAD, SolidCraft, xyzcadrs, xyzcadrs+fuzzyometry), 100-Punkte-Rubrik (Genauigkeit 40, Zeit 15, RAM 10, Parametrik 15, LOC 10, Mesh 10). In allen komplexen Referenzbauteilen bestehen alle sieben Tools `spec_ok`; die Unterschiede liegen in Zeit, RAM, Codeaufwand, Parametrik und Glätte.

| Disziplin / Bauteil | Bestes Tool | Punkte | Runner-up | Beobachtung |
|---|---|---:|---|---|
| Mechanik / Lagerbock (D1) | FreeCAD | 98,6 | OpenSCAD 85,0 | FreeCAD 0,30 s, exakt; xyzcadrs braucht mehr LOC |
| Elektronik / Gehäuse mit Rippen (D2) | FreeCAD | 97,2 | OpenSCAD 86,7 | FreeCAD 0,61 s; CadQuery/build123d viel RAM |
| Organik / Kugelketten-Griff (D3) | xyzcadrs | 88,9 | xyzcadrs+fuzzy 87,2 | fuzzy glätteste Oberfläche (0,7 % >45°), +3,3 % Volumen; OpenSCAD 66,8 s |
| Getriebe / Stirnzahnrad N=17 (D4) | OpenSCAD | 90,8 | FreeCAD 88,5 | OpenSCAD 2,64 s/70 MB; FreeCAD 2,46 s/86 MB |
| Fluidtechnik / Pumpenlaufrad (D5) | FreeCAD | 96,6 | OpenSCAD 89,3 | alle 7 spezifikationskonform; implizite Tools ~78 |
| Filtration / Faltenfilter (D6) | OpenSCAD | 92,5 | SolidCraft 91,4 | dünne Falten (1,4 mm): implizite Tools 77 |
| Kettentrieb / Kettenrad N=12 (D7) | FreeCAD | 93,5 | OpenSCAD 91,8 | Zahnrad-Generator parametrisch wiederverwendet |
| Apparatebau / Rohrbündel-Wärmetauscher (D8) | FreeCAD | 97,8 | OpenSCAD 85,2 | 7 Rohre + 2 Stutzen, 0,42 s/98 MB; alle 7 bestehen |
| Welle-Nabe / Flanschkupplung (D9) | FreeCAD | 97,0 | OpenSCAD 87,1 | Passfeder-Nut + 4 Schraubenlöcher, 0,41 s |
| Lagerungen / Stehlager (D10) | FreeCAD | 96,1 | OpenSCAD 93,3 | Gehäuse quer zur Achse (Y), alle 7 exakt |
| Evolventenverzahnung / echtes Evolventenrad (D11) | FreeCAD | 89,3 | SolidCraft 88,1 | BSpline-Flanken 1,0 s/104 MB; SolidCraft natives gear.insert 13 LOC; xyzcadrs implizites inv()-Feld 85,5 |
| Verrundungen/Fasen / Klemmplatte R3+1,5-mm-Fasen (D12) | FreeCAD | 95,8 | SolidCraft 88,2 | native fillet/chamfer 0,6–1,6 s; OpenSCAD hull() 15 s → Platz 7 (79,3) |

- **Gleichungsgetriebene Profile (z. B. Evolvente): FreeCAD** (BSpline + echte Bögen, 1,0 s/104 MB), gefolgt von **SolidCraft** (natives `gear.insert` mit Modul/Zähnezahl/Winkel, kürzester Code) und **xyzcadrs** (analytisches implizites Feld mit derselben Formel); CadQuery/build123d korrekt, aber mehr Randbedingungen; OpenSCAD nur Polygonzug.
- **Verrundungen/Fasen: FreeCAD, CadQuery, build123d, SolidCraft** nutzen ihre nativen fillet/chamfer-Operationen (0,6–1,6 s, exakt am analytischen Volumen); **OpenSCAD** nur über hull()/Minkowski (hier 15 s) — bei verrundeten Teilen teuer; implizite Felder brauchen SDF-Formeln für Rundungen/Fasen.

**Kurzempfehlung:**
- **Maßhaltige Mechanik/Elektronik/Fluid-/Antriebsteile (Bohrungen, Bossen, Rippen, Zähne aus Primitiven): FreeCAD** — schnell, ressourcenschonend, exakte B-Rep-Volumina; OpenSCAD dicht dahinter und für CSG-Zahnräder sogar vorn.
- **Organische/freiformige Bauteile mit glatten Übergängen: xyzcadrs bzw. xyzcadrs+fuzzyometry** — schnellste implizite Erzeugung, beste Glätte mit fuzzyometry, aber mehr LOC und Volumenfehler durch Blends.
- **Konsistenter Allrounder: SolidCraft** (Ranks meist 3–4, schnell, API-Fallback nötig); **build123d/CadQuery** korrekt, aber höherer RAM; **OpenSCAD** schnell bei CSG, langsam bei vielen Kugeln/Hoch-`$fn`.
- **LLM-seitig** (E1/E12): Modellwahl ist aufgabenabhängig; Cheatsheets semantisch testen, Token-Budget ≥32768 für Reasoning, deterministischen Validator immer vorschalten.

Details: `docs/COMPLEX_BENCHMARK.md`, `docs/AMBITIOUS_PARTS.md`, `docs/COMPLEX_LLM.md`, `docs/SCORING_SENSITIVITY.md`, `docs/E1_SENSITIVITY.md`.
