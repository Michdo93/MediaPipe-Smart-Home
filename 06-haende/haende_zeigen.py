"""Hände in Echtzeit erkennen und einzeichnen (Kapitel 6).

  python3 06-haende/haende_zeigen.py                 # Webcam
  python3 06-haende/haende_zeigen.py --quelle testdaten/rps/paper --max-bilder 4
"""
import sys
import time
from pathlib import Path

import cv2

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mpsmarthome import aufgaben, cli, quellen, zeichnen  # noqa: E402

p = cli.parser(__doc__.splitlines()[0])
p.add_argument("--anzahl", type=int, default=2, help="höchstens so viele Hände")
p.add_argument("--speichern", help="letztes Bild mit Landmarken speichern")
args = p.parse_args()
cli.logging_einrichten(args.verbose)

quelle = quellen.oeffnen(args.quelle, args.breite, args.hoehe)
# Fotos aus einem Ordner haben nichts miteinander zu tun -> jedes für sich (IMAGE),
# Kamera und Video -> mit Verfolgung von Bild zu Bild (VIDEO)
modus = "bild" if isinstance(quelle, quellen.OrdnerQuelle) else "video"
with quelle, aufgaben.haende(modus, anzahl=args.anzahl) as erkenner:
    print(quelle.beschreibung, "- Laufmodus", aufgaben.MODI[modus].name)
    for bild in quellen.begrenzt(quelle, args.max_bilder):
        t = time.perf_counter()
        if modus == "bild":
            ergebnis = erkenner.detect(aufgaben.mp_bild(bild.bgr))
        else:
            ergebnis = erkenner.detect_for_video(aufgaben.mp_bild(bild.bgr), bild.zeit_ms)
        ms = (time.perf_counter() - t) * 1000
        seiten = [h[0].category_name for h in ergebnis.handedness]
        print(f"Bild {bild.nummer:3d}: {len(seiten)} Hand/Hände {seiten}  {ms:5.1f} ms")
        zeichnen.haende(bild.bgr, ergebnis)
        zeichnen.text(bild.bgr, f"{len(seiten)} Hand/Hände  {ms:.0f} ms")
        if not cli.fenster(args, "Haende", bild.bgr):
            break
    cli.aufraeumen(args)
    if args.speichern:
        cv2.imwrite(args.speichern, bild.bgr)
        print("gespeichert:", args.speichern)
