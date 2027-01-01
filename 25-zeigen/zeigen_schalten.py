"""Zeigen und schalten: wer eine Sekunde auf eine Lampe zeigt, schaltet sie um (Kapitel 25).

Ausgewertet wird nur der Zeigefinger (Hand Landmarker); die Lampe muss in `--halten`
Sekunden durchgehend getroffen werden. Danach wechselt sie zwischen ON und OFF.
"""
import asyncio
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mpsmarthome import aufgaben, cli, config, quellen, zeigen, zonen  # noqa: E402
from mpsmarthome.rest import OpenHAB  # noqa: E402

log = logging.getLogger("zeigen")


async def main(args):
    lampen = zonen.laden(args.lampen)
    ziel_seit, ziel_alt, geschaltet = None, None, None
    async with OpenHAB.aus_config(config.laden()) as oh:
        with quellen.oeffnen(args.quelle) as quelle, \
                aufgaben.haende("video", anzahl=1) as haende:
            for bild in quellen.begrenzt(quelle, args.max_bilder):
                h, w = bild.bgr.shape[:2]
                r = haende.detect_for_video(aufgaben.mp_bild(bild.bgr), bild.zeit_ms)
                strahl = r.hand_landmarks and zeigen.zeigefinger(r.hand_landmarks[0], w, h)
                lampe = zeigen.ziel(*strahl, lampen, w, h) if strahl else None
                if lampe is None or lampe is not ziel_alt:
                    ziel_alt, ziel_seit = lampe, bild.zeit_ms
                    if lampe is None:
                        geschaltet = None            # Hand weg: nächstes Zeigen zählt
                    continue
                if lampe is geschaltet or bild.zeit_ms - ziel_seit < args.halten * 1000:
                    continue
                alt = await oh.zustand(lampe.item)
                neu = "OFF" if alt == "ON" else "ON"
                await oh.senden(lampe.item, neu, immer=True)
                log.info("%s: %s %s -> %s", lampe.name, lampe.item, alt, neu)
                geschaltet = lampe


p = cli.parser(__doc__.splitlines()[0])
p.add_argument("--lampen", default="25-zeigen/lampen.yaml")
p.add_argument("--halten", type=float, default=1.0, help="Sekunden zeigen bis zum Schalten")
args = p.parse_args()
cli.logging_einrichten(args.verbose)
asyncio.run(main(args))
