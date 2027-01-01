"""Gesichter finden mit dem Face Detector (Kapitel 11).

Gibt je Bild die gefundenen Gesichter aus: Sicherheit, Rahmen und die Breite des
Gesichts in Prozent der Bildbreite. Mit --bild-speichern werden Rahmen und die sechs
Schlüsselpunkte in ein Ergebnisbild gezeichnet.
"""
import sys
from pathlib import Path

import cv2

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mpsmarthome import aufgaben, cli, quellen  # noqa: E402

PUNKTE = ["rechtes Auge", "linkes Auge", "Nasenspitze", "Mund",
          "rechtes Ohr", "linkes Ohr"]       # aus Sicht der Person

p = cli.parser(__doc__.splitlines()[0])
p.set_defaults(quelle="testdaten/samples")
p.add_argument("--bild-speichern", help="Ordner für Ergebnisbilder")
args = p.parse_args()
cli.logging_einrichten(args.verbose)

print(f"{'Bild':22s} {'Gesichter':>9s} {'Sicherheit':>10s} {'Breite':>7s}")
with quellen.oeffnen(args.quelle) as quelle, aufgaben.gesichter("bild") as finder:
    for bild in quellen.begrenzt(quelle, args.max_bilder):
        h, w = bild.bgr.shape[:2]
        r = finder.detect(aufgaben.mp_bild(bild.bgr))
        name = Path(bild.name).name or f"Bild {bild.nummer}"
        if not r.detections:
            print(f"{name:22s} {0:9d}")
        for i, d in enumerate(r.detections):
            box = d.bounding_box
            print(f"{name if i == 0 else '':22s} {len(r.detections) if i == 0 else '':>9} "
                  f"{d.categories[0].score:10.2f} {100 * box.width / w:6.1f}%")
            if args.bild_speichern:
                cv2.rectangle(bild.bgr, (box.origin_x, box.origin_y),
                              (box.origin_x + box.width, box.origin_y + box.height),
                              (0, 200, 0), 3)
                for k in d.keypoints:
                    cv2.circle(bild.bgr, (int(k.x * w), int(k.y * h)), 5, (0, 0, 255), -1)
        if args.bild_speichern:
            Path(args.bild_speichern).mkdir(parents=True, exist_ok=True)
            cv2.imwrite(str(Path(args.bild_speichern) / name), bild.bgr)
