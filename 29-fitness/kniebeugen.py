"""Kniebeugen zählen und an openHAB melden (Kapitel 29).

Signal: Mittel beider Kniewinkel (Weltkoordinaten). Eine Kniebeuge beginnt im Stand
(über `--oben` Grad), geht unter `--unten` Grad und endet wieder im Stand.
"""
import asyncio
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mpsmarthome import aufgaben, cli, config, koerper, quellen  # noqa: E402
from mpsmarthome.rest import OpenHAB  # noqa: E402
from mpsmarthome.zaehler import Wiederholungen  # noqa: E402

log = logging.getLogger("fitness")
P = koerper.P


def kniewinkel(welt) -> float:
    links = koerper.winkel(welt[P["Hüfte L"]], welt[P["Knie L"]], welt[P["Knöchel L"]])
    rechts = koerper.winkel(welt[P["Hüfte R"]], welt[P["Knie R"]], welt[P["Knöchel R"]])
    return (links + rechts) / 2


async def main(args):
    # fallend: erst über "oben" (Stand), dann unter "unten" (Hocke), zurück über "oben"
    zaehler = Wiederholungen(hoch=args.oben, tief=args.unten, min_ms=600, fallend=True)
    async with OpenHAB.aus_config(config.laden()) as oh:
        alt = await oh.zustand("iFitness_Kniebeugen")
        start = int(float(alt)) if alt not in (None, "NULL", "UNDEF") else 0
        with quellen.oeffnen(args.quelle) as quelle, aufgaben.pose("video") as pose:
            for bild in quellen.begrenzt(quelle, args.max_bilder):
                r = pose.detect_for_video(aufgaben.mp_bild(bild.bgr), bild.zeit_ms)
                if not r.pose_world_landmarks:
                    continue
                if zaehler(kniewinkel(r.pose_world_landmarks[0]), bild.zeit_ms):
                    summe = start + zaehler.anzahl
                    log.info("%5.1f s: Kniebeuge %d (heute %d)",
                             bild.zeit_ms / 1000, zaehler.anzahl, summe)
                    await oh.setzen("iFitness_Kniebeugen", summe)


p = cli.parser(__doc__.splitlines()[0])
p.set_defaults(quelle="testdaten/bewegt/kniebeugen.mp4")
p.add_argument("--oben", type=float, default=150.0, help="Kniewinkel im Stand")
p.add_argument("--unten", type=float, default=110.0, help="Kniewinkel in der Hocke")
args = p.parse_args()
cli.logging_einrichten(args.verbose)
asyncio.run(main(args))
