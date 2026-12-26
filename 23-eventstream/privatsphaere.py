"""Kamera-Auswertung mit Privatsphäre-Schalter aus openHAB (Kapitel 23).

Das Programm beobachtet iMediaPipe_Privat über den Eventstream. Steht der Schalter auf
ON, wertet es keine Bilder aus und meldet den Status „privat“; bei OFF geht es weiter.
"""
import asyncio
import logging
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mpsmarthome import aufgaben, cli, config, quellen  # noqa: E402
from mpsmarthome.rest import OpenHAB  # noqa: E402

p = cli.parser(__doc__.splitlines()[0])
p.add_argument("--sekunden", type=float, default=0, help="nach N Sekunden beenden")
args = p.parse_args()
cli.logging_einrichten(args.verbose)
log = logging.getLogger("privat")
cfg = config.laden()
ITEMS = cfg["items"]


class Zustand:
    privat = False


async def rueckkanal(oh: OpenHAB):
    """Schalterstellung beim Start lesen, danach jede Änderung über SSE übernehmen."""
    Zustand.privat = await oh.zustand(ITEMS["privat"]) == "ON"
    log.info("Privatsphäre beim Start: %s", "ON" if Zustand.privat else "OFF")
    async for item, wert in oh.beobachten([ITEMS["privat"]]):
        Zustand.privat = wert == "ON"
        log.info("Eventstream: %s -> %s", item, wert)


async def auswerten(oh: OpenHAB):
    quelle = quellen.oeffnen(args.quelle, args.breite, args.hoehe)
    with quelle, aufgaben.haende("video", anzahl=1) as erkenner:
        status, n, t0 = None, 0, time.monotonic()
        for bild in quelle:
            neu = "privat" if Zustand.privat else "aktiv"
            if neu != status:
                status = neu
                await oh.setzen(ITEMS["status"], status)
                log.info("Status: %s", status)
            if not Zustand.privat:
                erkenner.detect_for_video(aufgaben.mp_bild(bild.bgr), bild.zeit_ms)
                n += 1
            if time.monotonic() - t0 >= 1.0:
                await oh.setzen(ITEMS["bildrate"], round(n / (time.monotonic() - t0), 1))
                n, t0 = 0, time.monotonic()
            await asyncio.sleep(0.03)          # wie eine Kamera mit gut 30 Bildern/s


async def main():
    async with OpenHAB.aus_config(cfg) as oh:
        aufgaben_liste = [asyncio.create_task(rueckkanal(oh)),
                          asyncio.create_task(auswerten(oh))]
        if args.sekunden:
            await asyncio.sleep(args.sekunden)
            for a in aufgaben_liste:
                a.cancel()
            await asyncio.gather(*aufgaben_liste, return_exceptions=True)
            await oh.setzen(ITEMS["status"], "beendet")
        else:
            await asyncio.gather(*aufgaben_liste)


asyncio.run(main())
