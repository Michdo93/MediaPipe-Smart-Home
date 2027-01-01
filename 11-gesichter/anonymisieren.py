"""Gesichter unkenntlich machen, bevor ein Bild das Haus verlässt (Kapitel 11).

Für Schnappschüsse an Türklingel, Messenger oder Cloud: jedes gefundene Gesicht wird
mit einem großzügigen Rand stark verpixelt.
"""
import argparse
import sys
from pathlib import Path

import cv2

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mpsmarthome import aufgaben, cli  # noqa: E402


def verpixeln(bgr, box, rand=0.3, kacheln=8):
    h, w = bgr.shape[:2]
    dx, dy = int(box.width * rand), int(box.height * rand)
    x0, y0 = max(0, box.origin_x - dx), max(0, box.origin_y - dy)
    x1 = min(w, box.origin_x + box.width + dx)
    y1 = min(h, box.origin_y + box.height + dy)
    teil = bgr[y0:y1, x0:x1]
    klein = cv2.resize(teil, (kacheln, kacheln), interpolation=cv2.INTER_AREA)
    bgr[y0:y1, x0:x1] = cv2.resize(klein, (x1 - x0, y1 - y0),
                                   interpolation=cv2.INTER_NEAREST)


p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
p.add_argument("eingabe")
p.add_argument("ausgabe")
args = p.parse_args()
cli.logging_einrichten()

bgr = cv2.imread(args.eingabe)
with aufgaben.gesichter("bild") as finder:
    gesichter = finder.detect(aufgaben.mp_bild(bgr)).detections
for d in gesichter:
    verpixeln(bgr, d.bounding_box)
cv2.imwrite(args.ausgabe, bgr)
print(f"{len(gesichter)} Gesicht(er) verpixelt -> {args.ausgabe}")
