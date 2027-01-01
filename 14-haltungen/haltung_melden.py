"""Haltung bestätigt an openHAB melden (Kapitel 14).

Eine Haltung gilt erst, wenn sie in `--bestaetigen` Bildern hintereinander erkannt
wurde; ohne Person wird "niemand" gemeldet.
"""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mpsmarthome import aufgaben, cli, config, haltung, quellen  # noqa: E402
from mpsmarthome.entprellen import Bestaetigung  # noqa: E402
from mpsmarthome.rest import OpenHAB  # noqa: E402


async def main(args):
    bestaetigt = Bestaetigung(args.bestaetigen)
    async with OpenHAB.aus_config(config.laden()) as oh:
        with quellen.oeffnen(args.quelle) as quelle, \
                aufgaben.pose("video") as erkenner:
            for bild in quellen.begrenzt(quelle, args.max_bilder):
                r = erkenner.detect_for_video(aufgaben.mp_bild(bild.bgr), bild.zeit_ms)
                if r.pose_landmarks:
                    m = haltung.merkmale(r.pose_world_landmarks[0], r.pose_landmarks[0])
                    jetzt = haltung.haltung(m)
                else:
                    jetzt = "niemand"
                neu = bestaetigt(jetzt)
                if neu is not None:
                    print(f"Bild {bild.nummer:3d} ({bild.zeit_ms / 1000:4.1f} s): {neu}")
                    await oh.setzen(args.item, neu)
        print(f"{args.item} = {await oh.zustand(args.item)}")


p = cli.parser(__doc__.splitlines()[0])
p.set_defaults(quelle="testdaten/samples/gesture_video.mp4")
p.add_argument("--item", default="iMultimedia_Haltung")
p.add_argument("--bestaetigen", type=int, default=10)
args = p.parse_args()
cli.logging_einrichten(args.verbose)
asyncio.run(main(args))
