"""Eine Pose je Person: erst Personen finden, dann jeden Ausschnitt einzeln auswerten
(Kapitel 19).

Der Object Detector liefert Rahmen, der Pose Landmarker bekommt je Person einen
vergrößerten Ausschnitt. Die Landmarken werden in Bildkoordinaten zurückgerechnet.
"""
import statistics
import sys
import time
from collections import Counter
from pathlib import Path

import cv2

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mpsmarthome import aufgaben, cli, quellen, zeichnen  # noqa: E402


def ausschnitt(bgr, box, rand=0.25, hoehe=256):
    """Rahmen um `rand` vergrößern, ausschneiden und auf `hoehe` Pixel skalieren."""
    h, w = bgr.shape[:2]
    dx, dy = int(box.width * rand), int(box.height * rand)
    x0, y0 = max(0, box.origin_x - dx), max(0, box.origin_y - dy)
    x1 = min(w, box.origin_x + box.width + dx)
    y1 = min(h, box.origin_y + box.height + dy)
    teil = bgr[y0:y1, x0:x1]
    faktor = hoehe / teil.shape[0]
    teil = cv2.resize(teil, None, fx=faktor, fy=faktor, interpolation=cv2.INTER_CUBIC)
    return teil, (x0, y0, x1 - x0, y1 - y0)


def zurueckrechnen(landmarken, feld):
    """Normierte Koordinaten des Ausschnitts -> Pixel im Gesamtbild."""
    x0, y0, bw, bh = feld
    return [(x0 + p.x * bw, y0 + p.y * bh) for p in landmarken]


def zeichnen_pose(bgr, punkte):
    for a, b in zeichnen.POSE:
        pa, pb = punkte[a], punkte[b]
        cv2.line(bgr, (int(pa[0]), int(pa[1])), (int(pb[0]), int(pb[1])),
                 (0, 200, 255), 1, cv2.LINE_AA)


p = cli.parser(__doc__.splitlines()[0])
p.set_defaults(quelle="testdaten/vtest.avi", max_bilder=300)
p.add_argument("--bild-speichern", help="ein Ergebnisbild (Nummer 150) als PNG")
args = p.parse_args()
cli.logging_einrichten(args.verbose)

personen, posen, zeiten = Counter(), Counter(), []
with quellen.oeffnen(args.quelle) as quelle, aufgaben.objekte("video") as finder, \
        aufgaben.pose("bild", modell="pose_full") as pose:
    for bild in quellen.begrenzt(quelle, args.max_bilder):
        t = time.perf_counter()
        rahmen = finder.detect_for_video(aufgaben.mp_bild(bild.bgr), bild.zeit_ms)
        gefunden = 0
        for d in rahmen.detections:
            teil, feld = ausschnitt(bild.bgr, d.bounding_box)
            r = pose.detect(aufgaben.mp_bild(teil))
            if r.pose_landmarks:
                gefunden += 1
                if args.bild_speichern and bild.nummer == 150:
                    zeichnen_pose(bild.bgr, zurueckrechnen(r.pose_landmarks[0], feld))
        zeiten.append((time.perf_counter() - t) * 1000)
        personen[len(rahmen.detections)] += 1
        posen[gefunden] += 1
        if args.bild_speichern and bild.nummer == 150:
            cv2.imwrite(args.bild_speichern, bild.bgr)

n = sum(posen.values())
print(f"{n} Bilder, im Mittel {sum(k * v for k, v in personen.items()) / n:.1f} Personen "
      f"und {sum(k * v for k, v in posen.items()) / n:.1f} Posen je Bild")
print("Posen je Bild: " + "  ".join(f"{k}:{posen[k]}" for k in sorted(posen)))
print(f"Rechenzeit {statistics.median(zeiten):.1f} ms je Bild (Median)")
