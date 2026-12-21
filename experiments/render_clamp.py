"""Render figure for E17-A2 screw clamp (F-clamp)."""
from __future__ import annotations
import os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "experiments"))
import asm_clamp
from render_vise import state_tiles


def main():
    base = asm_clamp.make_states()
    st = {}
    labels = {"werkstueck_30mm": "Werkstück 30 mm (s=30, X_slide=82, Raststift 90)",
              "werkstueck_80mm": "Werkstück 80 mm (s=80, X_slide=122, Raststift 130)",
              "max_open_200mm": "Maximal offen (s=200, X_slide=242, Raststift 250)"}
    for k, v in base.items():
        st[k] = dict(v)
        st[k]["label"] = labels[k]
    p30 = base["werkstueck_30mm"]["poses"]
    off = {"festbuegel": [-40, 0, 0], "backe_fest": [-40, 0, 0], "gleitbuegel": [55, 0, 0],
           "steckstift": [55, 0, 35], "druckplatte": [95, 0, 0], "spindel": [40, 0, 0], "handgriff": [40, 0, 0]}
    ex = {}
    for name, pose in p30.items():
        if name.startswith("werkstueck"):
            continue
        o = off.get(name, [0, 0, 0])
        ex[name] = {"T": [pose["T"][0] + o[0], pose["T"][1] + o[1], pose["T"][2] + o[2]], "R": pose.get("R", [0, 0, 0])}
    st["exploded"] = {"poses": ex, "label": "Explosionsdarstellung (Raststift nach oben ausgezogen)"}
    out = state_tiles("clamp", asm_clamp, st,
                      os.path.join(ROOT, "publication", "figures", "fig_e17_clamp.png"),
                      "E17 Schraubzwinge (F-Klemme, 8 Mechanismusteile) — zwei Klemmfälle, Maximalöffnung, Explosion",
                      "Raststift in Schienenloch (Teilung 20 mm), Gleitbügel mit Schienenslot, Spindel TR12×3 durch Boss (28 mm Umschlingung), Kugelkopf-Druckplatte; Werkstücke als Prüfteile.",
                      "Befund: 0 Interferenzen in allen drei Zuständen; Stift immer im Raster (50+20k); Gewindeumschlingung 28 mm (~9 Gänge) konstant; Spindel selbsthemmend (5,20°<6,84°). Details: docs/ASSEMBLY_CLAMP.md",
                      cols=2, cell=(900, 650))
    print("done", out)


if __name__ == "__main__":
    main()
