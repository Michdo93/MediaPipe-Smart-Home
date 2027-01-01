"""Dreh-Dimmer: die Neigung der offenen Hand stellt einen Dimmer (Kapitel 9).

Nullpunkt ist die Haltung, in der die Hand zuerst erkannt wird (= 50 %). Von dort
60° nach rechts gekippt = 0 %, 60° nach links gekippt = 100 %.
Ein Totband von 5 % verhindert, dass der Wert bei ruhiger Hand zittert; mit
--item geht jeder neue Wert an openHAB.
"""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mpsmarthome import aufgaben, bewegung, cli, config, quellen  # noqa: E402
from mpsmarthome.entprellen import Totband  # noqa: E402
from mpsmarthome.rest import OpenHAB  # noqa: E402


def prozent(winkel: float, bereich: float = 60.0) -> int:
    """Winkel in Grad auf 0…100 % abbilden, außerhalb von ±bereich begrenzt."""
    return round(50 + 50 * max(-1.0, min(1.0, winkel / bereich)))


async def main(args):
    oh = OpenHAB.aus_config(config.laden()) if args.item else None
    if oh:
        await oh.__aenter__()
    totband = Totband(5)
    nullpunkt = None
    with quellen.oeffnen(args.quelle) as quelle, \
            aufgaben.haende("video", anzahl=1) as erkenner:
        for bild in quellen.begrenzt(quelle, args.max_bilder):
            r = erkenner.detect_for_video(aufgaben.mp_bild(bild.bgr), bild.zeit_ms)
            if not r.hand_landmarks:
                nullpunkt = None                    # Hand weg: neu ausrichten
                continue
            h, w = bild.bgr.shape[:2]
            roh = bewegung.drehwinkel(r.hand_landmarks[0], w, h)
            if nullpunkt is None:
                nullpunkt = roh
            winkel = roh - nullpunkt
            wert = totband(prozent(winkel))
            if wert is not None:
                print(f"Bild {bild.nummer:3d}: {winkel:+6.1f}°  ->  {wert:3d} %")
                if oh:
                    await oh.setzen(args.item, wert)
    if oh:
        await oh.__aexit__(None, None, None)


p = cli.parser(__doc__.splitlines()[0])
p.set_defaults(quelle="testdaten/bewegt/drehen.mp4")
p.add_argument("--item", help="Dimmer-Item in openHAB, z. B. iWohnzimmer_Licht_Dimmer")
args = p.parse_args()
cli.logging_einrichten(args.verbose)
asyncio.run(main(args))
