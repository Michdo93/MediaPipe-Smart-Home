"""Region of Interest: nur den Ausschnitt auswerten, der zählt (Kapitel 17).

Vergleicht den Object Detector auf dem ganzen Bild mit demselben Detektor auf dem
umschließenden Rechteck einer Zone: gefundene Personen und Rechenzeit.
"""
import statistics
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mpsmarthome import aufgaben, cli, quellen, zonen  # noqa: E402

p = cli.parser(__doc__.splitlines()[0])
p.set_defaults(quelle="testdaten/vtest.avi", max_bilder=300)
p.add_argument("--zonen", default="17-zonen/zonen_vtest.yaml")
p.add_argument("--zone", default="eingang")
args = p.parse_args()
cli.logging_einrichten(args.verbose)

zone = next(z for z in zonen.laden(args.zonen) if z.name == args.zone)
ergebnis = {"ganzes Bild": [0, []], "nur ROI": [0, []]}
with quellen.oeffnen(args.quelle) as quelle, aufgaben.objekte("bild") as finder:
    for bild in quellen.begrenzt(quelle, args.max_bilder):
        h, w = bild.bgr.shape[:2]
        x0, y0 = (int(v) for v in zone.polygon(w, h).min(axis=0))
        x1, y1 = (int(v) for v in zone.polygon(w, h).max(axis=0))
        roi = np.ascontiguousarray(bild.bgr[y0:y1, x0:x1])

        t = time.perf_counter()
        alle = finder.detect(aufgaben.mp_bild(bild.bgr)).detections
        ergebnis["ganzes Bild"][1].append((time.perf_counter() - t) * 1000)
        ergebnis["ganzes Bild"][0] += zonen.belegung([zone], alle, w, h)[zone.name]

        t = time.perf_counter()
        teil = finder.detect(aufgaben.mp_bild(roi)).detections
        ergebnis["nur ROI"][1].append((time.perf_counter() - t) * 1000)
        for d in teil:                      # Rahmen zurück ins Gesamtbild schieben
            d.bounding_box.origin_x += x0
            d.bounding_box.origin_y += y0
        ergebnis["nur ROI"][0] += zonen.belegung([zone], teil, w, h)[zone.name]

print(f"Zone {zone.name}: Ausschnitt {x1 - x0}x{y1 - y0} von {w}x{h} Pixeln")
for name, (summe, zeiten) in ergebnis.items():
    print(f"{name:12s} {summe / len(zeiten):4.2f} Personen je Bild in der Zone, "
          f"{statistics.median(zeiten):5.1f} ms")
