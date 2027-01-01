"""Wer ist da? Person erkennen, an openHAB melden und ihr Profil einstellen (Kapitel 28)."""
import asyncio
import logging
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mpsmarthome import aufgaben, cli, config, profile, quellen  # noqa: E402
from mpsmarthome.entprellen import Bestaetigung  # noqa: E402
from mpsmarthome.rest import OpenHAB  # noqa: E402

log = logging.getLogger("profile")


async def main(args):
    einstellungen = yaml.safe_load(Path(args.profile).read_text(encoding="utf-8"))
    personen = profile.laden(args.personen)
    bestaetigt = Bestaetigung(einstellungen.get("bestaetigen", 5))
    async with OpenHAB.aus_config(config.laden()) as oh:
        with quellen.oeffnen(args.quelle) as quelle, aufgaben.gesichter("bild") as finder, \
                aufgaben.merkmale("bild") as einbetter:
            for bild in quellen.begrenzt(quelle, args.max_bilder):
                v = profile.gesicht_vektor(bild.bgr, finder, einbetter)
                name, wert = (profile.wer(v, personen, einstellungen["grenze"])
                              if v is not None else (None, 0.0))
                neu = bestaetigt(name)
                if neu is None:
                    continue
                log.info("%s erkannt (Ähnlichkeit %.2f)", neu, wert)
                await oh.setzen("iMediaPipe_Person", neu)
                for item, befehl in (einstellungen["personen"].get(neu) or {}).items():
                    await oh.senden(item, befehl, immer=True)
                    log.info("  %s -> %s", item, befehl)


p = cli.parser(__doc__.splitlines()[0])
p.add_argument("--personen", default="models/personen.npz")
p.add_argument("--profile", default="28-profile/personen.yaml")
args = p.parse_args()
cli.logging_einrichten(args.verbose)
asyncio.run(main(args))
