"""Personen unkenntlich machen, bevor ein Bild gespeichert oder gezeigt wird (Kapitel 16).

Zwei Verfahren:
  maske   Selfie-Segmenter: je Pixel, wie sicher dort eine Person ist (für Nahaufnahmen)
  rahmen  Object Detector: Rahmen um jede Person (auch für entfernte Personen)
Die betroffenen Bereiche werden grob verpixelt.
"""
import sys
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mpsmarthome import aufgaben, cli, quellen  # noqa: E402

p = cli.parser(__doc__.splitlines()[0])
p.add_argument("--verfahren", choices=["maske", "rahmen"], default="rahmen")
p.add_argument("--speichern", help="letztes Bild (links Original, rechts verpixelt)")
p.add_argument("--schwelle", type=float, default=0.3)
args = p.parse_args()
cli.logging_einrichten(args.verbose)


def grob(bgr):
    h, w = bgr.shape[:2]
    klein = cv2.resize(bgr, (max(1, w // 16), max(1, h // 16)))
    return cv2.resize(klein, (w, h), interpolation=cv2.INTER_NEAREST)


def maske_aus_segmenter(segmentierer, bild):
    r = segmentierer.segment_for_video(aufgaben.mp_bild(bild.bgr), bild.zeit_ms)
    return np.squeeze(r.confidence_masks[0].numpy_view()) > args.schwelle


def maske_aus_rahmen(detektor, bild):
    r = detektor.detect_for_video(aufgaben.mp_bild(bild.bgr), bild.zeit_ms)
    m = np.zeros(bild.bgr.shape[:2], bool)
    for d in r.detections:
        b = d.bounding_box
        x, y = max(0, b.origin_x), max(0, b.origin_y)
        m[y:b.origin_y + b.height, x:b.origin_x + b.width] = True
    return m


if args.verfahren == "maske":
    erkenner, maske_von = aufgaben.maske("video"), maske_aus_segmenter
else:
    erkenner, maske_von = aufgaben.objekte("video", 0.3), maske_aus_rahmen

with quellen.oeffnen(args.quelle, args.breite, args.hoehe) as quelle, erkenner:
    for bild in quellen.begrenzt(quelle, args.max_bilder):
        m = maske_von(erkenner, bild)
        ausgabe = np.where(m[..., None], grob(bild.bgr), bild.bgr)
        if bild.nummer % 100 == 0:
            print(f"Bild {bild.nummer:3d}: {m.mean():5.1%} des Bilds verpixelt")
        if not cli.fenster(args, "Privatsphaere", ausgabe):
            break
    cli.aufraeumen(args)
    if args.speichern:
        cv2.imwrite(args.speichern, np.hstack([bild.bgr, ausgabe]))
        print("gespeichert:", args.speichern)
