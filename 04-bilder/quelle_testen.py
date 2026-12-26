"""Bildquelle öffnen, Bildrate messen und ein Standbild speichern (Kapitel 4).

Beispiele:
  python3 04-bilder/quelle_testen.py                      # erste Webcam
  python3 04-bilder/quelle_testen.py --quelle picam       # Pi-Kameramodul
  python3 04-bilder/quelle_testen.py --quelle rtsp://kamera.local:554/stream1
  python3 04-bilder/quelle_testen.py --quelle testdaten/vtest.avi
"""
import sys
import time
from pathlib import Path

import cv2

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mpsmarthome import cli, quellen  # noqa: E402

args = cli.parser(__doc__.splitlines()[0]).parse_args()
cli.logging_einrichten(args.verbose)
Path("output").mkdir(exist_ok=True)

with quellen.oeffnen(args.quelle, args.breite, args.hoehe) as quelle:
    print(quelle.beschreibung)
    start = time.monotonic()
    n = 0
    letztes = None
    for bild in quellen.begrenzt(quelle, args.max_bilder or 100):
        n += 1
        letztes = bild
        if not cli.fenster(args, "Quelle", bild.bgr):
            break
    dauer = time.monotonic() - start
    cli.aufraeumen(args)

if letztes is None:
    sys.exit("keine Bilder empfangen")
h, w = letztes.bgr.shape[:2]
print(f"{n} Bilder in {dauer:.2f} s -> {n / dauer:.1f} Bilder/s (gelesen)")
print(f"Bildgröße {w}x{h}, Zeitstempel des letzten Bilds {letztes.zeit_ms} ms")
cv2.imwrite("output/standbild.jpg", letztes.bgr)
print("Standbild: output/standbild.jpg")
