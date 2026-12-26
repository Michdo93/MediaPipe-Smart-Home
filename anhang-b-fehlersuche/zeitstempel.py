"""Laufmodus VIDEO: Zeitstempel müssen streng steigen (Anhang B).

Wertet dasselbe Video zweimal mit demselben Erkenner aus. Beim zweiten Durchgang
beginnen die Zeitstempel wieder bei 0 – MediaPipe lehnt das ab.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mpsmarthome import aufgaben, cli, quellen  # noqa: E402

p = cli.parser(__doc__.splitlines()[0])
p.set_defaults(quelle="testdaten/vtest.avi", max_bilder=10)
args = p.parse_args()
cli.logging_einrichten(args.verbose)

with aufgaben.haende("video") as erkenner:
    for durchgang in (1, 2):
        with quellen.oeffnen(args.quelle) as quelle:
            for bild in quellen.begrenzt(quelle, args.max_bilder):
                erkenner.detect_for_video(aufgaben.mp_bild(bild.bgr), bild.zeit_ms)
        print(f"Durchgang {durchgang}: {args.max_bilder} Bilder, letzter Zeitstempel "
              f"{bild.zeit_ms} ms")
