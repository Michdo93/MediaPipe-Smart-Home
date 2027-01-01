"""Gestenschalter fürs Wohnzimmer: Handformen und Bewegungen (Kapitel 24).

  python3 24-gestenschalter/wohnzimmer.py --quelle 0

Der Gesture Recognizer liefert in einem Durchgang Handform und Landmarken. Handformen
schalten Szenen; mit offener Hand werden Bewegungen ausgewertet.
Was welche Geste bewirkt, steht in wohnzimmer.yaml.
"""
import asyncio
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mpsmarthome import aufgaben, bewegung, cli, config, quellen  # noqa: E402
from mpsmarthome.schalter import ausfuehren, offen  # noqa: E402
from mpsmarthome.entprellen import Bestaetigung  # noqa: E402
from mpsmarthome.rest import OpenHAB  # noqa: E402

async def main(args):
    profil = yaml.safe_load(Path(args.profil).read_text(encoding="utf-8"))
    formen = {k: v for k, v in profil["handformen"].items() if isinstance(v, dict)}
    min_sicher = profil["handformen"].get("min_sicherheit", 0.6)
    bestaetigt = Bestaetigung(profil["handformen"].get("bestaetigen", 8))
    spur = bewegung.Spur()
    async with OpenHAB.aus_config(config.laden()) as oh:
        with quellen.oeffnen(args.quelle) as quelle, \
                aufgaben.gesten("video", anzahl=1) as erkenner:
            for bild in quellen.begrenzt(quelle, args.max_bilder):
                r = erkenner.recognize_for_video(aufgaben.mp_bild(bild.bgr), bild.zeit_ms)
                form = None
                if r.gestures and r.gestures[0][0].score >= min_sicher:
                    form = r.gestures[0][0].category_name
                # 1. Handformen
                neu = bestaetigt(form if form in formen else None)
                if neu:
                    await ausfuehren(oh, formen[neu], neu)
                # 2. Bewegungen nur mit offener Hand
                if not offen(r, form, bild.bgr.shape):
                    spur.leeren()
                    continue
                spur.hinzu(bild.zeit_ms, *bewegung.handmitte(r.hand_landmarks[0]))
                geste = bewegung.wischen(spur) or bewegung.kreis(spur)
                if geste and geste in profil["bewegungen"]:
                    await ausfuehren(oh, profil["bewegungen"][geste], geste)
                    spur.leeren()


p = cli.parser(__doc__.splitlines()[0])
p.add_argument("--profil", default="24-gestenschalter/wohnzimmer.yaml")
args = p.parse_args()
cli.logging_einrichten(args.verbose)
asyncio.run(main(args))
