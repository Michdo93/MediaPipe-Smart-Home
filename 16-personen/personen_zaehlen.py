"""Personen im Bild zählen und an openHAB melden (Kapitel 16).

Object Detector (EfficientDet-Lite0, Klasse „person“), Anzahl über mehrere Bilder
geglättet: gemeldet wird der Median der letzten Bilder, und nur bei Änderung.
"""
import asyncio
import logging
import statistics
import sys
from collections import deque
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mpsmarthome import aufgaben, cli, config, quellen  # noqa: E402
from mpsmarthome.rest import OpenHAB  # noqa: E402

p = cli.parser(__doc__.splitlines()[0])
p.add_argument("--sicherheit", type=float, default=0.4)
p.add_argument("--fenster", type=int, default=30, help="Bilder für den Median")
p.add_argument("--item", default="iMediaPipe_Personen")
p.add_argument("--ohne-openhab", action="store_true")
args = p.parse_args()
cli.logging_einrichten(args.verbose)
log = logging.getLogger("personen")


async def main():
    letzte = deque(maxlen=args.fenster)
    gemeldet = None
    roh_aenderungen = 0
    vorher = None
    oh = None if args.ohne_openhab else OpenHAB.aus_config(config.laden())
    if oh:
        await oh.__aenter__()
    quelle = quellen.oeffnen(args.quelle, args.breite, args.hoehe)
    with quelle, aufgaben.objekte("video", args.sicherheit) as erkenner:
        for bild in quellen.begrenzt(quelle, args.max_bilder):
            r = erkenner.detect_for_video(aufgaben.mp_bild(bild.bgr), bild.zeit_ms)
            anzahl = len(r.detections)
            roh_aenderungen += anzahl != vorher
            vorher = anzahl
            letzte.append(anzahl)
            geglaettet = int(statistics.median(letzte))
            if geglaettet != gemeldet and len(letzte) == letzte.maxlen:
                gemeldet = geglaettet
                log.info("Bild %3d (%5.1f s): %d Personen", bild.nummer,
                         bild.zeit_ms / 1000, gemeldet)
                if oh:
                    await oh.setzen(args.item, gemeldet)
    if oh:
        await oh.__aexit__(None, None, None)
    print(f"{bild.nummer + 1} Bilder, Rohwert hat sich {roh_aenderungen}-mal geändert")


asyncio.run(main())
