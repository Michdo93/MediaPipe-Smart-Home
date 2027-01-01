"""Leselicht: wer im Sessel sitzt, bekommt nach kurzer Zeit die Szene Lesen (Kapitel 26).

Bedingung: Pose erkannt, Haltung "sitzen" und Hüftmitte in der Zone des Sessels –
`--an` Sekunden lang. Ist der Sessel `--aus` Sekunden leer, endet die Szene.
"""
import asyncio
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mpsmarthome import aufgaben, cli, config, haltung, quellen, zonen  # noqa: E402
from mpsmarthome.koerper import P, mitte  # noqa: E402
from mpsmarthome.rest import OpenHAB  # noqa: E402

log = logging.getLogger("leselicht")


def sitzt_im_sessel(r, sessel, w, h) -> bool:
    if not r.pose_landmarks:
        return False
    bild, welt = r.pose_landmarks[0], r.pose_world_landmarks[0]
    if not haltung.haltung(haltung.merkmale(welt, bild)).startswith("sitzen"):
        return False
    huefte = mitte(bild[P["Hüfte L"]], bild[P["Hüfte R"]])
    return sessel.enthaelt(huefte.x * w, huefte.y * h, w, h)


async def main(args):
    sessel = zonen.laden(args.zone)[0]
    lesen, seit, letzter = False, None, None
    async with OpenHAB.aus_config(config.laden()) as oh:
        with quellen.oeffnen(args.quelle) as quelle, aufgaben.pose("video") as pose:
            for bild in quellen.begrenzt(quelle, args.max_bilder):
                h, w = bild.bgr.shape[:2]
                r = pose.detect_for_video(aufgaben.mp_bild(bild.bgr), bild.zeit_ms)
                jetzt = sitzt_im_sessel(r, sessel, w, h)
                if jetzt != letzter:                  # Wechsel: Uhr neu starten
                    letzter, seit = jetzt, bild.zeit_ms
                    log.info("%5.1f s: %s", bild.zeit_ms / 1000,
                             "sitzt im Sessel" if jetzt else "Sessel leer")
                dauer = (bild.zeit_ms - seit) / 1000
                if jetzt and not lesen and dauer >= args.an:
                    lesen = True
                    await oh.senden(sessel.item, "ON", immer=True)
                    log.info("%5.1f s: %s ON", bild.zeit_ms / 1000, sessel.item)
                elif not jetzt and lesen and dauer >= args.aus:
                    lesen = False
                    await oh.senden("iMultimedia_Hue_Lampen_Schalter", "OFF", immer=True)
                    await oh.setzen(sessel.item, "OFF")
                    log.info("%5.1f s: Licht aus, %s OFF", bild.zeit_ms / 1000, sessel.item)


p = cli.parser(__doc__.splitlines()[0])
p.set_defaults(quelle="testdaten/bewegt/lesen.mp4")
p.add_argument("--zone", default="26-leselicht/sessel.yaml")
p.add_argument("--an", type=float, default=3.0, help="Sekunden sitzen bis Szene Lesen")
p.add_argument("--aus", type=float, default=10.0, help="Sekunden leer bis Licht aus")
args = p.parse_args()
cli.logging_einrichten(args.verbose)
asyncio.run(main(args))
