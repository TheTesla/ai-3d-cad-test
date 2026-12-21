# Adversarial Critic Review (R6)

Automatisch eingeholte Red-Team-Kritik (Modelle: GLM-5.3-Flash, DeepSeek-V4.1-Flash) auf Protokoll und Ergebnisse. Die Antworten sind Rohgutachten; meine Einordnung folgt in der Publikation.


## Gutachten: glm

# Adversarial Critique (R6) — Protokoll & Ergebnisse

## 1. Top-Schwachstellen

### S1 — Die „v2-Rescue"-Konfundierung verfälscht die Kernbefunde F1/F2/F6
Das ist die schwerwiegendste Schwelle. Die Primäranalyse mischt zwei Populationen:

- **DeepSeek:** 5 Zellen trugen im Erstlauf das 8192-Token-Limit vollständig im Reasoning (leerer Content). Diese Zellen wurden mit 32768 Tokens wiederholt (`*_b32k`) und **5/5 bestanden**. Die Primäranalyse zählt die Wiederholung, nicht den Erstlauf.
- **GLM:** 6 Fuzzyometry-Zellen litten unter dem fehlerhaften Cheatsheet (`max` statt `min` als Union). Nach Cheatsheet-Korrektur (v2) wurde DeepSeek 0/3 → 3/3, GLM blieb 0/3.

Damit ist die Behauptung „DeepSeek 20/21 (95 %) vs. GLM 10/21 (48 %)" **kein sauberer Modellvergleich**, sondern ein Vergleich zwischen einem Modell, das Budget- und Cheatsheet-Rescues erhielt, und einem Modell, das (bei Fuzzyometry) einen nachweislich falschen Prompt bekam und keine Rescue-Runde erhielt. Konkret:

- Die 5 DeepSeek-Rescues sind **keine Modellfähigkeit**, sondern ein Artefakt der Infrastruktur. Ohne Rescue wären es 15/21 (71 %) — der Abstand zu GLM schrumpft von 47 auf 23 Prozentpunkte.
- Die 3 GLM-Fuzzy-Fails beruhen auf einem **vom Versuchsleiter verursachten Cheatsheet-Fehler**. Diese Zellen sind als GLM-Fähigkeitsnachweis unbrauchbar; sie belegen eher die Gegenseite (F6 selbst sagt: Cheatsheet-Fehler sind modellunabhängig wirksam — DeepSeek überstand denselben Fehler nicht im Erstlauf).
- F6 behauptet „DeepSeek verbesserte sich von 0/3 auf 3/3, GLM blieb 0/3" — aber GLM erhielt **keinen v2-Rerun** (oder es wird nicht berichtet). Ohne GLM-v2-Daten ist „GLM bleibt 0/3" keine Fähigkeitsaussage, sondern eine Datenlücke.

**Konsequenz:** F1 („Modellfähigkeit dominiert Tool-Wahl") ist in dieser Form nicht haltbar. Die korrekte Aussage wäre: „Unter gemischten Bedingungen (mit/ohne Rescue, mit/ohne korrektes Cheatsheet) liegt DeepSeek vor GLM" — was wesentlich schwächer ist.

### S2 — E2-Reparatur-Loop: McNemar p=0,0625 wird als „hilft moderat" verkauft, ist aber nicht signifikant
F5 titelt „Deterministischer Reparatur-Loop hilft moderat". Bei n=42, 5 verbessert, 0 verschlechtert, exakter McNemar p=0,0625 ist das **nicht signifikant** auf α=0,05. Der Befund ist konsistent mit „kein Effekt". Zusätzlich:

- 7 Zellen verbrauchten alle 3 Reparaturrunden erfolglos (Tokens ges. bis 21 685 in einer Zelle). Der Loop ist teuer und hilft nur bei einem Teil der Fehlerklassen.
- 5 GLM-Zellen **regredierten** von baubar zu `syntax` — der Loop kann aktiv schaden. „0 verschlechtert" in der Aggregattabelle (functional_ok) verschleiert das: Die Regression zeigt sich in der Fehlerklasse, nicht im Binärerfolg, weil die Zellen vorher schon functional_ok=False waren. Die Metrik ist zu grob, um Schaden zu messen.
- Die Reparaturrunden-Verteilung (1×30, 2×4, 3×1, 4×7) zeigt: Der Loop wird fast nur von GLM-Zellen genutzt, die ohnehin scheitern. Der Nutzen konzentriert sich auf wenige Zellen.

**Konsequenz:** F5 sollte lauten „kein signifikanter Nachweis eines Nutzens; Hinweis auf möglichen moderaten Effekt; Risiko von Regressionen in Fehlerklassen dokumentiert". Nicht „hilft moderat".

### S3 — E5/E6-Reviewer- und Selbstbewertungs-Experimente sind zu klein, um die behaupteten Schlüsse zu tragen
- **E5:** n=8 pro Bedingung (6 Defekte + 2 saubere Referenzen). „Sensitivität 6/6" und „Spezifität 2/2" sind bei n=2 sauberen Referenzen **statistisch bedeutungslos** (Wilson-KI für 2/2 reicht von ~16 % bis ~100 %). Die Behauptung „mit Rohmetriken sind beide 8/8 korrekt" beruht auf 2 Negative-Beispielen.
- **E6:** n=6 (3 Erfolge, 3 Fehlschläge). „Evidenz hilft DeepSeek, nicht GLM" ist ein Vergleich von 6/6 vs. 4/6 — bei n=6 ist der Unterschied zwischen 4/6 und 6/6 nicht signifikant (Fisher exakt p≈0,45). Die Schlussfolgerung „Evidenz hilft DeepSeek, nicht GLM" ist eine Anekdote, kein Befund.
- **E9-Judge-Bias (F11):** „GLM-Gutachter bewertet GLM-Entwürfe mit 4/5 vs. DeepSeek-Gutachter 1–2,5/5" — bei n=2 GLM-Entwürfen. Das ist eine Beobachtung an 2 Datenpunkten, keine „modellabhängige Bewertungsverzerrung". Zudem: Die GLM-Entwürfe waren nach deterministischen Metriken tatsächlich schlechter (2 Körper, Wanddicke 0,96 mm, CadQuery Build-Fail). Der „Bias" könnte teilweise korrekte Bewertung sein — die GLM-Entwürfe waren objektiv schlechter. Der Judge-Bias-Befund ist konfundiert mit echter Qualitätsdifferenz.

**Konsequenz:** F11 sollte als explorativ/hypothesengenerierend markiert werden, nicht als Befund.

### S4 — E3-Cheatsheet-Ablation: n=6, keine Kontrolle für Task-Difficulty, und die „mit Cheatsheet"-Spalte ist inkonsistent mit E1
E3 testet nur T1 (Rohrhalter) mit 3 Tools × 2 Modelle = 6 Zellen. Behauptung: „Cheatsheet-Grounding ist entscheidend". Probleme:

- **Kein A/B innerhalb derselben Zelle:** Die „mit Cheatsheet"-Ergebnisse stammen aus E1 (andere Runs, ggf. v2-Reruns). Das ist kein kontrollierter Vergleich, sondern ein Querverweis auf eine andere Experimentreihe mit möglicherweise anderem Zustand (Cheatsheet-Fehler, Token-Budget, Temperatur).
- **GLM xyzcadrs+fuzzyometry „mit" = False:** In E1 (v2) war GLM Fuzzy 0/3 — aber der v2-Cheatsheet war korrigiert. Wenn GLM mit korrektem Cheatsheet scheitert, ist das ein GLM-Befund, kein Cheatsheet-Befund. Die Tabelle vermischt beide.
- **n=6, 0/6 build_ok:** Bei 0/6 ist der Wilson-KI für die Erfolgsquote [0 %, 46 %]. „Entscheidend" ist eine starke Behauptung bei einer Stichprobe, die auch mit 46 % Erfolg kompatibel ist.

**Konsequenz:** F6 sollte lauten „Hinweis auf Wichtigkeit von Cheatsheets bei seltenen Tools; kontrollierter A/B-Test mit mehr Zellen nötig".

### S5 — E4-Rollen-Pipeline: Der Vergleich ist nicht fair (unterschiedliche Reparaturbudgets, Reviewer-Feedback unklar)
F7 behauptet „kein Qualitätsgewinn, deutliche Mehrkosten". Probleme:

- **E4-Zellen mit 2 Versuchen** (z. B. T1 OpenSCAD deepseek, 2 Versuche, 32 092 Tokens): Die Pipeline enthielt Reparatur. Die E1-Teilmenge war Single-Shot. Wenn die Pipeline Reparatur erlaubt, muss der Vergleichsarm dieselbe Reparaturmöglichkeit haben — sonst vergleicht man Pipeline+Reparatur vs. Single-Shot ohne Reparatur.
- **E1-Teilmenge 10/12:** Welche 12 Zellen? OpenSCAD/CadQuery × 3 Aufgaben × 2 Modelle. In E1 waren davon GLM CadQuery T1 und GLM OpenSCAD T1 spec-fail (laut Zellmatrix). Die E4-Tabelle zeigt GLM CadQuery T1 spec=False, GLM OpenSCAD T1 spec=True — **die Pipeline hat GLM OpenSCAD T1 von fail auf pass gebracht** (E1: spec_probes-Fail, E4: pass). Das ist ein Qualitätsgewinn in 1/12 Zellen, der in F7 nicht erwähnt wird, während GLM OpenSCAD T2 von pass auf fail kippte (E1 pass → E4 fail). Netto 0, aber die Richtung ist nicht „kein Unterschied", sondern „Verschiebung ohne Nettoeffekt".
- **Reviewer-Output `unknown`/falsche Fails:** Wenn der Reviewer in der Pipeline teils falsch urteilt, ist die Pipeline nicht das getestete System — sie ist Pipeline + fehlerhafter Komponente. Der Befund „Pipeline hilft nicht" könnte „Reviewer hilft nicht" sein.

**Konsequenz:** F7 sollte die 2 Zellen mit Richtungswechsel explizit nennen und den Reviewer-Beitrag abtrennen.

### S6 — E9: n=4, und der „offene Brief" ist nicht wirklich offen
E9 hat 4 Zellen (2 Tools × 2 Modelle). Behauptungen in F8: „Dokumentation ist mit expliziter Dateiliste auch offen erreichbar, Geometrie bleibt der Engpass". Bei n=4 ist das eine Anekdote. Zusätzlich:

- **Der Brief ist nicht offen:** F8 sagt „ohne feste Maße/Liste", aber der OSH-Score ist 8/8 in allen 4 Zellen — d. h. die Dateiliste war offenbar doch explizit im Prompt (sonst wäre der Score nicht deterministisch 8/8). Wenn die Dateiliste im Prompt steht, ist der Brief nur „offen in den Maßen", nicht in der Struktur.
- **GLM CadQuery build=False, aber OSH-Score 8/8:** Ein Paket mit nicht bauendem Code erhält volle Dokupunkte. Das zeigt, dass der OSH-Score **Geometrie-Blindheit** hat — er misst Dokumentationscompliance, nicht Nachbaubarkeit. F8 erkennt das („Geometrie bleibt der Engpass"), aber der Score selbst ist dann als OSHW-Metrik fragwürdig: Ein nicht nachbaubarer „Öffner" erfüllt die OSHW-Definition nicht (K5 im CRITIQUE.md selbst!).

**Konsequenz:** OSH-Score sollte um Geometrie-Abhängigkeit erweitert werden (Score nur gültig bei spec_ok) oder als reine Doku-Compliance-Metrik relabelt werden.

### S7 — Probes sind handgewählte Punkte, keine Metrologie
Die spec_ok-Definition beruht auf „alle Probes" — handgewählte Solid/Void-Punkte. Risiken:

- **Falsch-Negative:** Ein geometrisch korrektes Teil kann an einer Probe scheitern, weil die Probe an einer Kante/Toleranzgrenze liegt. E8 zeigt genau das: GLM CadQuery probe_acc 0,64–0,95 — die Zelle kippt an Probes, nicht an Geometrie. F10 sagt „Ein Einzellauf kann bei knapp verfehlten Probes kippen". Das heißt: **Ein Teil der spec_ok-Fails sind Messartefakte, nicht Geometriefehler.**
- **Falsch-Positive:** Handgewählte Probes können Löcher/Defekte übersehen, die zwischen den Probes liegen. Ohne Slicer-Check oder vollständige Metrologie bleibt das unbestimmt.
- **Bbox ±1,5 mm und Volumen ±10 %** sind großzügige Toleranzen; ein Teil kann spec_ok sein und trotzdem nicht passen.

**Konsequenz:** Die Fehlerklasse `spec_probes` (8/42 in E1) ist eine **Mischklasse** aus echten Geometriefehlern und Probe-Toleranzartefakten. F2 („Die meisten Fehler sind semantische Geometriefehler") ist damit nicht belegt — ein Teil könnte Probe-Rauschen sein.

### S8 — E7-Mikrobenchmark: LOC-Vergleich ist nicht vergleichbar, und die Referenzgeometrie ist trivial
- **LOC 5–15:** OpenSCAD 6 LOC vs. xyzcadrs 12 LOC — aber die LOC zählen nicht Boilerplate (Import, Setup, Export). Ein Tool mit viel Boilerplate bei 5 LOC Kerncode vs. ein Tool mit 15 LOC ohne Boilerplate sind nicht vergleichbar. F9 räumt das ein („ohne Boilerplate-Vergleichbarkeit"), aber dann ist die Spalte im Ergebnis ohne Aussagekraft.
- **Referenzgeometrie 20×10×5 mit Loch d=3** ist eine Box mit Loch — die einfachste nicht-triviale Geometrie. Sie testet keine Fillets, keine Booleans-Ketten, keine Sketche, keine Mehrkörper-Assemblies. „Tool-Overhead ist klein" gilt nur für triviale Geometrie; bei komplexer Geometrie (viele Booleans, Sketche) können die Unterschiede dramatisch sein.
- **xyzcad (Legacy) 18 s / 724 MB Peak RSS:** Das ist ein Warnsignal, das im Befund nicht diskutiert wird — bei komplexerer Geometrie könnte Legacy xyzcad OOM-gefährdet sein (Cap 3200 MB).

**Consequence:** E7 belegt nur: „Für Box-mit-Loch sind alle Tools schnell und korrekt." Das ist ein Floor-Test, kein Capability-Test.

### S9 — E8: Temperatur-Ablation ist unterpowered und die Probe-Varianz wird falsch interpretiert
E8: 3 Repeats × 2 Temperaturen × 2 Tools × 2Temperatur — n=3 pro Zelle. „Temperatur hatte keinen erkennbaren Effekt" bei n=3 ist **kein Befund**, sondern das Fehlen eines Befunds. Bei n=3 pro Zelle ist die Power, einen moderaten Effekt zu finden, minimal.

- **GLM CadQuery probe_acc 0,64 bei T=0,2:** Das ist eine **große Varianz** (0,64 vs. 0,95). F10 sagt „Temperatur hatte keinen erkennbaren Effekt auf die Binärerfolge" — aber die Probe-Genauigkeit variiert stark. Das heißt: Bei T=0.2 (dem E1-Default!) variiert die Probe-Genauigkeit zwischen 0,64 und 0,95. **Das untergräbt die E1-Einzellauf-Metrik:** Wenn ein Einzellauf bei T=0.2 zwischen 0,64 und 0,95 probe_acc schwankt, dann sind die E1-Zellenergebnisse (spec_ok ja/nein) zu einem unbekannten Anteil Zufall.
- **E1 basiert auf Einzelläufen bei T=0.2** — genau der Bedingung, in der E8 die größte Varianz zeigt. Die E1-Rankings (F1, F2) sind damit zu einem unbekannten Anteil Run-Zufall.

**Konpeats:** F10 sollte lauten: „Einzellauf-Ergebnisse bei T=0.2 sind für Grenzfälle instabil; E1-Rankings für Grenzfälle unzuverlässig."

### S10 — E1-Zellmatrix: GLM T1 zeigt 2/7, aber die Zellmatrix zeigt 3 Fails (CadQuery, FreeCAD, xyzcadrs, xyzcadrs+fuzzy = 4 Fails)
Inkonsistenz: F1 sagt „GLM T1 2/7", die Zellmatrix zeigt für GLM T1: OpenSCAD --, CadQuery --, build123d SF, FreeCAD --, SolidCraft SF, xyzcadrs --, xyzcadfuzzy --. Das sind **5 Fails** (OpenSCAD, CadQuery, FreeCAD, xyzcadrs, xyzcadrs+fuzzy), nicht 2. Rechnung: 2 SF-Zellen / 7 = 2/7. OK, die Zellmatrix zeigt 2 SF-Zellen (build123d, SolidCraft). Konsistent. Aber F1 sagt „v. a. T1 (2/7)" — und die Fehlerklassen in der Zellmatrix zeigen 5 spec-Fails. Konsistent mit 2/7. Keine Inkonsistenz. (Selbstkorrektur: konsistent.)

### S10 (neu) — Token-Budget-Rescue betrifft nur DeepSeek, aber die Rescue-Bedingung ist nicht als Faktor modelliert
Die 5 DeepSeek-Rescues sind in der Primäranalyse als DeepSeek-Erfolg gezählt. Aber:

- **GLM erhielt nie die 32k-Bedingung** (war nicht betroffen, non-reasong). Fair. Aber: Die Rescue-Bedingung ist ein **Post-hoc-Protokollwechsel** — nach Sicht der Erstlauf-Ergebnisse wurde das Budget erhöht. Das ist ein adaptives Design ohne Präregistrierung. In einem sauberen Design wäre das Budget von Anfang an 32768 gewesen.
- **E9 zeigt, dass auch 32768 nicht reicht** (DeepSeek OpenSCAD brauchte 65536). D. h. die 8192→32768-Rescue war selbst noch zu klein — es ist Zufall, dass die 5 E1-Rescues bei 32k passten. Die Rescue-Schwelle ist willkürlich.

**Konsequenz:** Die Rescue-Logik ist ein unkontrollierter Faktor. Sauber wäre: max_tokens=65536 von Anfang an (oder Reasoning-Effort-Parameter), und Truncation als Fehlerklasse berichten.

### S11 — E4/E5/E6/E9-Judges: LLM bewertet LLM (Zirkelbezug), trotz Blindung
Trotz Blindung („Judge blind ohne Modellnamen") bleibt der Zirkel: LLM-Judge bewertet LLM-Output. F11 selbst zeigt (E9-Judges), dass GLM-Judge GLM-Entwürfe höher bewertet. D. h. die Blindung war **unwirksam** — die Artefakte sind stilistisch erkennbar (Code-Stil, Kommentare, README-Stil). „Judge blind ohne Modellnamen" ist bei LLM-Output eine Scheinblindung, wenn der Output-Stil das Modell verrät.

S5/E5/E6/E9-Judge-Daten sind damit doppelt konfundiert: kleine n × unwirksame Blindung.

### S12 — OSHW-Score 8/8 Deckeneffekt: Die Rubrik misst Datei-Existenz, nicht Qualität
Alle 14 T3-Zellen (E1) und alle 4 E9-Zellen: 8/8. Eine Metrik, die überall den Maximalwert erreicht, misst nichts. F7 sagt „Deckeneffekt, wie deterministischer Score in E1". Die Rubrik (Lizenz, README, BOM, …) prüft nur Existenz, nicht Inhalt: Eine BOM mit falschen Teilen, eine Lizenz ohne Kompatibilität, eine Druckanleitung mit falschen Parametern — alles 8/8. Die Metrik ist **sensitivitätslos** für Doku-Qualität.

### S13 — Keine physischen Validation
Kein Slicer, kein Druck. „printable" (Overhang ≤30 %, Wanddicke ≥1 mm, Bauraum) ist eine **Proxy-Metrik**. Overhang ≤30 % ist eine ungewöhnlich strenge Schwelle (typische FDM-Drucker schaffen 45–60° Overhang ohne Support); die Wahl der Schwelle ist nicht begründet. Wanddicke ≥1 mm ist für FDM ok, aber die p5-Wanddicke aus Mesh-Analyse ist eine Approximation. Ohne Slicer-Check (Slicing-Erfolg, Support-Volumen, Druckzeit) bleibt „printable" eine Behauptung.

### S14 — Aufgaben sind synthetisch, nicht aus realen OSH-Projekten
Die 3 Aufgaben (Rohrhalter, Gehäuse, Flaschenöffner) sind Standard-CAD-Übungen. Reale OSH-Projekte (z. K. Prusa-Teile, Voron-Teile) haben Toleranzen, Bauraum für Hardware (M3/M4), Selbsthaltung, Materialwahl. Die Aufgaben testen keine reale OSH-Fähigkeit. F-Limitationen räumen das ein, aber die FINDINGS-Titel („OSHW-Paket: explizite Checkliste → vollständig") suggerieren OSHW-Relevanz, die die Aufgaben nicht haben.

### S15 — Publikationsrisiko: „EIGENE ERKENNTNIS" enthält Rescue- und Cheatsheet-Konfundierungen
F1–F12 sind als [EIGENE ERKENNTNIS] markiert, aber F1/F2/F6 enthalten die Rescue- und Cheatsheet-Konfundierungen (S1). Wenn die Publikation diese Befunde ohne Konfundierungs-Diskussion als „Evidenzbasis" präsentiert, ist das ein Integritätsrisiko. Die Limitationen-Sektion erwähnt „v2-Reruns ändern die Stichprobe", aber F1/F2/F6 selbst tragen diese Konfundierung in den Kernaussagen.

---

## 2. Was trotz Kritik belastbar ist

1. **F3 (qualitative Fehlermechanismen)** ist belastbar: Die beschriebenen Fehler (Rotationsfehler, Boolean-Fallen, API-Halluzination, Sketch-Zentrierung) sind aus den Artefakten direkt ablesbar und deterministisch verifiziert. Das ist der wertvollste Teil des Datensatzes — konkret, reproduzierbar, lehrreich.
2. **F4 (Reasoning-Token-Budget als Konfundierung)** ist selbst ein belastbarer Befund: 5/21 DeepSeek-Zellen trunciert bei 8192, E9 brauchte 65536. Das ist eine praktische, handlungsleitende Erkenntnis für alle, die Reasoning-Modelle für Code-Generierung nutzen. (Ironisch: Der beste Befund ist die Dokumentation der eigenen Konfundierung.)
3. **F6-Cheatsheet-Fehler (max vs. min)** ist belastbar als **Methodenlektion**: Cheatsheets müssen semantisch mit Probes getestet werden. Der Fehler ist dokumentiert, die Korrektur ist nachvollziehbar.
4. **F9/E7 Floor-Test:** Alle Tools liefern für Box-mit-Loch wasserdichte Meshes, deterministische Volumina, funktionierende Parameteränderung. Das ist ein belastbarer Floor-Befund („kein Tool scheitert an Trivialem").
5. **F12/OOM-Guard:** Der Guard ist getestet (Hog-Kill bei 209 MB Peak vs. 150 MB Cap), Peak-RSS-Daten sind plausibel (468 MB max). Solide Infrastruktur-Arbeit.
6. **Negative Evidenz wird berichtet:** Timeouts, API-Fehler, Truncations, Cheatsheet-Fehler sind im Datensatz. Das ist methodisch sauber und selten.
7. **E2-Loop-Design:** Feedback ist rein deterministisch (kein LLM-Reviewer im Loop) — das Design ist sauber, nur die Interpretation („hilft moderat") übertreibt.
8. **E8 zeigt echte Instabilität:** Die Probe-Genauigkeits-Varianz (0,64–0 borderline) ist ein echter Befund über Einzellauf-Unzuverlässigkeit — auch wenn die Temperatur-Aussage unterpowered ist.

## 3. Konkrete Gegenmaßnahmen (priorisiert)

### P1 (kritisch): Re-Analyse von E1 ohne Rescue-Zellen und mit GLM-v2-Reruns
- Berichte E1 in **drei Varianten**: (a) Erstläufe pur (DeepSeek 15/21, GLM 10/21), (b) mit Token-Rescue (DeepSeek 20/21), (c) mit Token-Rescue + GLM-Fuzzy-v2-Reruns (GLM Fuzzy 0/3 → ?). Nur Variante (c) ist der faire Modellvergleich.
- **Führe die fehlenden GLM-Fuzzy-v2-Reruns durch** (3 Zellen, ~3 Läufe) — das ist die größte Datenlücke.
- Berichte die Truncation-Rate als eigenen Befund (F4 tut das schon — gut).

### P2 (hoch): E2-Ergebnis als nicht signifikant relabeln
- F5-Titel: „Deterministischer Reparatur-Loop: kein signifikanter Nachweis (p=0,0625), Hinweis auf moderaten Effekt, Regressionen dokumentiert".
- Ergänze eine Metrik, die Regressionen sichtbar macht: z. B. „Zellen, deren Fehlerklasse sich verschlechtert hat" (5 GLM-Zellen baubar→syntax). Die Binärmetrik functional_ok ist zu grob.
- Optional: Power-Analyse für n, das p<0.05 bei beobachteter Effektstärke (5/42 discordant pairs) bräuchte.

### P3 (hoch): E5/E6 als explorativ markieren und aufstocken
- E5: Auf ≥20 saubere Referenzen + ≥20 Defekte aufstocken, inkl. subtiler Meshing-Defekte (nicht code-sichtbar), um die behauptete Sensitivität zu testen.
- E6: n=6 → ≥20 Artefakte, balanciert. Erst dann „Evidenz hilft DeepSeek, nicht GLM" als Befund formulieren.
- E9-Judge-Bias: Trenne „Judge-Bias" von „objektiver Qualitätsdifferenz": Vergleiche Judge-Scores mit deterministischen Metriken pro Artefakt. Nur wenn Judge-Score und Metrik divergieren, liegt Bias vor. Bei GLM-Entwürfen mit objektiv schlechteren Metriken ist hoher GLM-Judge-Score nicht zwingend Bias — prüfe, ob der GLM-Judge die deterministischen Fails (2 Körper, Wanddicke  Judge-Score divergiert.

### P4 (hoch): E3 als kontrollierten A/B innerhalb derselben Zelle wiederholen
- Gleiche Zellen (Tool × Modell × T1), Cheatsheet an/aus, gleiche Runs, gleiche Budgets. Nicht E1 als „mit"-Arm verwenden.
- n ≥ 12 Zellen (3 Tools × 2 Modelle × 2 Repeats), um Wilson-KIs zu trennen.
- GLM-Fuzzy-v2-Ergebnis separat berichten (GLM-Fähigkeit vs. Cheatsheet-Effekt).

### P5 (mittel): E4-Ergebnis differenzieren
- Nenne die 2 Richtungswechsel-Zellen explizit (GLM OpenSCAD T1 fail→pass, GLM OpenSCad T2 pass→fail). „Netto 0" ist nicht „kein Unterschied", sondern „Verschiebung ohne Nettoeffekt".
- Trenne Pipeline-Effekt von Reviewer-Effekt: Führe eine Pipeline-Variante ohne Reviewer (nur Spec Engineer → CAD Engineer → Build) durch, um den Reviewer-Beitrag zu isolieren.
- Gleiche Reparaturbudgets in beiden Armen (E1-Teilmenge + 3 Reparaturrunden als Vergleichsarm = das ist E2-Teilmenge! **Nutze E2 als Vergleichsarm für E4**, nicht E1).

### P6 (mittel): OSH-Score um Geometrie-Gate erweitern
- OSH-Score nur gültig bei spec_ok=True; sonst „n/a (Geometrie fail)". Alternativ: OSH-Score × spec_ok als kombinierte Metrik.
- Rubrik um Inhaltsvalidierung erweitern: BOM-Teile plausibel? Lizenz SPDX-kompatibel? Druckparameter im plausiblen Bereich (Layerhöhe, Infill)? Statt Existenz → Plausibilität.

### P7 (mittel): Probes durch systematische Sampling ersetzen
- Ersetze handgewählte Probes durch: (a) systematisches Grid-Sampling (z. inside/outside-Klassifikation gegen Referenz-SDF), ( dense sampling an Kanten/Toleranzgrenzen. Berichte probe_acc als kontinuierliche Metrik, nicht nur Binär spec_ok.
- E8-Daten (probe_acc 0,64–0,95) zeigen, dass die Binärmetrik Grenzfälle kippen lässt. Berichte E1-Ergebnisse mit probe_acc als Sensitivitätsanalyse: Wie viele spec_ok=False-Zellen haben probe_acc ≥0,8 („knapp verfehlt") vs. <0,5 („klar fail")?

### P8 (mittel): E7 um nicht-triviale Geometrie erweitern
- Füge eine zweite Referenzgeometrie hinzu: z. B. Gehäuse mit Fillets, Bohrungen, Sketche, Mehrkörper-Assembly (das T2-Gehäuse als Referenzimplementierung). Testet Booleans-Ketten, Sketche, Toleranzen.
- LOC ohne Boilerplate: Berichte LOC mit und ohne Boilerplate getrennt, oder verwende AST-basierte Komplexitätsmetrik statt LOC.
- xyzcad (Legacy) 724 MB Peak RSS: Diskutiere OOM-Risiko bei komplexer Geometrie.

### P9 (niedrig): E8 aufstocken
- n=3 → n=10 Repeats für die Grenzfall-Zellen (GLM CadQuery), um die Probe-Varianz zu quantifizieren. Temperatur-Aussage zurückziehen oder als „kein Effekt nachweisbar bei n=3" formulieren.

### P10 (niedrig): Publikations-Integrität
- F1/F2/F6 müssen die Rescue-/Cheatsheet-Konfundierung **im Befundtext** diskutieren, nicht nur in Limitationen. Vorschlag: F1 umformulieren zu „Unter gemischten Bedingungen (Rescue + korrigiertes Cheatsheet) liegt DeepSeek vor GLM; unter Erstlauf-Bedingungen ist der Abstand kleiner (15/21 vs.  numbers10/21)".
- OSH-Score-Deckeneffekt: In der Publikation als „Doku-Compliance-Metrik mit Deckeneffekt" relabeln, nicht als OSHW-Qualitätsmetrik.
- „printable"-Schwelle Overhang ≤30 % begründen oder auf 45° ändern (Standard-FDM) und Sensitivitätsanalyse über Schwellenwerte.

### P11 (niedrig): Slicer-Validation als Folgeexperiment
- Slice alle 30 functional_ok-STLs (PrusaSlicer/Cura CLI) und berichte: Slicing-Erfolg, Support-Volumen, geschätzte Druckzeit, Material. Das ist deterministisch, billig, und macht „printable" von Proxy zu näherer Validierung.

### P12 (niedrig): Aufgaben aus realen OSH-Projekten
- Für die Publikation: 1–2 Aufgaben aus realen OSH-Projekten (z. B. Voron-Teile, Prusa-Teile mit M3-Toleranzen, Selbsthaltung) ableiten. Testet reale OSH-Fähigkeit statt CAD-Übungsaufgaben.

---

## Zusammenfassung für den Versuchsleiter

Der Datensatz ist methodisch bemerkenswert ehrlich (negative Evidenz, dokumentierte Cheatsheet-Fehler, Truncation-Raten) — aber die **Kernbehauptung F1 („Modellfähigkeit dominiert Tool-Wahl") ist durch die Rescue-/Cheatsheet-Konfundierung nicht belegt**. Die korrekte Aussage ist schwächer: „DeepSeek liegt vor GLM unter gemischten Bedingungen; unter Erstlauf-Bedingungen ist der Abstand kleiner (15/21 vs. 10/21)". Die zweitgrößte Schwäche ist die **Probe-Metrik**: E8 zeigt, dass Einzellauf-Probe-Ergebnisse kippen können (0,64–0,95), d. h. ein Teil der E1-Fails sind Messartefakte, nicht Geometriefehler. Die drittgrößte Schwäche ist die **Statistik**: E2 (p=0,0625) und E5/E6 (n=6–8) tragen Behauptungen, die ihre Stichprobengröße nicht trägt.

Priorität: P1 (Re-Analyse + GLM-v2-Reruns) vor allem anderen — ohne P1 ist F1 nicht publikationsfähig. Dann P2/P3 (Statistik-Relabeling), dann P7 (Probe-Metrik), dann die übrigen.

**Belastbar bleiben:** F3 (Fehlermechanismen), F4 (Token-Budget), F6-Lektion (Cheatsheet-Validierung), E7-Floor-Test, OOM-Guard, negative Evidenz-Kultur.

## Gutachten: deepseek


