"""Personen je Zone zählen und an openHAB melden (Kapitel 17).

Object Detector wie in Kapitel 16; jede Person zählt in der Zone, in der ihr Fußpunkt
liegt. Je Zone: Median der letzten Bilder, bestätigt über n Bilder (Kapitel 18).
"""
import asyncio
import logging
import statistics
import sys
from collections import deque
from pathlib import Path

import cv2

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mpsmarthome import aufgaben, cli, config, quellen, zonen  # noqa: E402
from mpsmarthome.entprellen import Bestaetigung  # noqa: E402
from mpsmarthome.rest import OpenHAB  # noqa: E402

p = cli.parser(__doc__.splitlines()[0])
p.set_defaults(quelle="testdaten/vtest.avi", max_bilder=300)
p.add_argument("--zonen", default="17-zonen/zonen_vtest.yaml")
p.add_argument("--fenster", type=int, default=30, help="Bilder für den Median")
p.add_argument("--bestaetigen", type=int, default=5, help="n für Bestaetigung")
p.add_argument("--ohne-openhab", action="store_true")
p.add_argument("--bild-speichern", help="Bild Nummer 150 mit Zonen als PNG")
args = p.parse_args()
cli.logging_einrichten(args.verbose)
log = logging.getLogger("zonen")


async def main():
    liste = zonen.laden(args.zonen)
    verlauf = {z.name: deque(maxlen=args.fenster) for z in liste}
    bestaetigt = {z.name: Bestaetigung(args.bestaetigen) for z in liste}
    oh = None if args.ohne_openhab else OpenHAB.aus_config(config.laden())
    if oh:
        await oh.__aenter__()
    with quellen.oeffnen(args.quelle) as quelle, aufgaben.objekte("video") as finder:
        for bild in quellen.begrenzt(quelle, args.max_bilder):
            h, w = bild.bgr.shape[:2]
            r = finder.detect_for_video(aufgaben.mp_bild(bild.bgr), bild.zeit_ms)
            jetzt = zonen.belegung(liste, r.detections, w, h)
            if args.bild_speichern and bild.nummer == 150:
                zonen.zeichnen(bild.bgr, liste, jetzt)
                for d in r.detections:
                    x, y = zonen.fusspunkt(d.bounding_box)
                    cv2.circle(bild.bgr, (int(x), int(y)), 5, (0, 0, 255), -1)
                cv2.imwrite(args.bild_speichern, bild.bgr)
            for z in liste:
                verlauf[z.name].append(jetzt[z.name])
                if len(verlauf[z.name]) < args.fenster:
                    continue
                wert = bestaetigt[z.name](int(statistics.median(verlauf[z.name])))
                if wert is not None:
                    log.info("Bild %3d: %-8s %d", bild.nummer, z.name, wert)
                    if oh and z.item:
                        await oh.setzen(z.item, wert)
    if oh:
        await oh.__aexit__(None, None, None)


asyncio.run(main())
