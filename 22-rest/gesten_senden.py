"""Gesten erkennen und an openHAB senden (Kapitel 22).

  python3 22-rest/gesten_senden.py --quelle 0
Gesten aus dem k-NN-Modell (Kapitel 10), Zuordnung zu Items in profile/wohnzimmer.yaml.
"""
import asyncio
import logging
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mpsmarthome import aufgaben, cli, config, entprellen, quellen  # noqa: E402
from mpsmarthome import gestenklassifikator as gk  # noqa: E402
from mpsmarthome.rest import OpenHAB  # noqa: E402

p = cli.parser(__doc__.splitlines()[0])
p.add_argument("--profil", default="22-rest/profile/wohnzimmer.yaml")
p.add_argument("--modell", default="models/eigene_gesten_knn.npz")
args = p.parse_args()
cli.logging_einrichten(args.verbose)
log = logging.getLogger("gesten")

cfg = config.laden()
profil = yaml.safe_load(Path(args.profil).read_text(encoding="utf-8"))
klassifikator = gk.Klassifikator.laden(args.modell)
bestaetigung = entprellen.Bestaetigung(int(profil.get("bestaetigen", 3)))


def geste_erkennen(erkenner, bild, modus):
    mp_bild = aufgaben.mp_bild(bild.bgr)
    r = (erkenner.detect(mp_bild) if modus == "bild"
         else erkenner.detect_for_video(mp_bild, bild.zeit_ms))
    if not r.hand_landmarks:
        return None
    h, w = bild.bgr.shape[:2]
    m = gk.merkmale(r.hand_landmarks[0], w, h, r.handedness[0][0].category_name)
    geste, anteil = klassifikator.vorhersagen(m)
    return geste if anteil >= 0.6 else None


async def main():
    quelle = quellen.oeffnen(args.quelle, args.breite, args.hoehe)
    modus = "bild" if isinstance(quelle, quellen.OrdnerQuelle) else "video"
    async with OpenHAB.aus_config(cfg) as oh:
        with quelle, aufgaben.haende(modus, anzahl=1) as erkenner:
            for bild in quellen.begrenzt(quelle, args.max_bilder):
                geste = geste_erkennen(erkenner, bild, modus)
                bestaetigt = bestaetigung(geste)
                log.debug("Bild %d: %s", bild.nummer, geste)
                if bestaetigt and bestaetigt in profil["gesten"]:
                    aktion = profil["gesten"][bestaetigt]
                    gesendet = await oh.senden(aktion["item"], aktion["befehl"])
                    await oh.setzen(cfg["items"]["geste"], bestaetigt)
                    log.info("Bild %3d: %-8s -> %s %s%s", bild.nummer, bestaetigt,
                             aktion["item"], aktion["befehl"],
                             "" if gesendet else " (unverändert)")
                await asyncio.sleep(0)       # anderen Aufgaben Zeit geben


asyncio.run(main())
