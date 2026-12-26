"""Kurzen Testclip aufnehmen, z. B. für die Gesten- und Haltungskapitel (Kapitel 4).

  python3 04-bilder/aufnehmen.py --sekunden 8 clips/daumen_hoch.mp4

Drei Sekunden Vorlauf, dann wird aufgenommen. Die Clips bleiben auf dem eigenen Rechner.
"""
import sys
import time
from pathlib import Path

import cv2

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mpsmarthome import cli, quellen  # noqa: E402

p = cli.parser(__doc__.splitlines()[0])
p.add_argument("datei", help="Zieldatei, z. B. clips/faust.mp4")
p.add_argument("--sekunden", type=float, default=8.0)
p.add_argument("--vorlauf", type=float, default=3.0)
args = p.parse_args()
cli.logging_einrichten(args.verbose)
Path(args.datei).parent.mkdir(parents=True, exist_ok=True)

with quellen.oeffnen(args.quelle, args.breite or 640, args.hoehe or 480) as quelle:
    schreiber = None
    start = time.monotonic()
    n = 0
    for bild in quelle:
        t = time.monotonic() - start
        vorschau = bild.bgr.copy()
        if t < args.vorlauf:
            cv2.putText(vorschau, f"{args.vorlauf - t:.0f}", (20, 60),
                        cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 200, 255), 3)
        else:
            if schreiber is None:
                h, w = bild.bgr.shape[:2]
                schreiber = cv2.VideoWriter(args.datei, cv2.VideoWriter_fourcc(*"mp4v"),
                                            30.0, (w, h))
                print(f"Aufnahme läuft ({w}x{h}) ...")
            schreiber.write(bild.bgr)
            n += 1
            cv2.circle(vorschau, (30, 30), 12, (0, 0, 255), -1)
            if t >= args.vorlauf + args.sekunden:
                break
        if not cli.fenster(args, "Aufnahme", vorschau):
            break
    if schreiber:
        schreiber.release()
    cli.aufraeumen(args)
print(f"{n} Bilder gespeichert in {args.datei}")
