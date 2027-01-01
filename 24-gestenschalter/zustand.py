"""Zustände der Wohnzimmer-Geräte aus openHAB lesen (Kapitel 24)."""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mpsmarthome import config  # noqa: E402
from mpsmarthome.rest import OpenHAB  # noqa: E402

ITEMS = ["iMediaPipe_Letzte_Geste", "iSzene_Kinoabend", "iMultimedia_Samsung_TV_Power",
         "iMultimedia_Samsung_TV_Kanal", "iMultimedia_Samsung_TV_Lautstaerke",
         "iMultimedia_Hue_Lampen_Helligkeit", "iMultimedia_Somfy_Rollladen_Steuerung"]


async def main():
    async with OpenHAB.aus_config(config.laden()) as oh:
        for item in sys.argv[1:] or ITEMS:
            print(f"{item:40s} {await oh.zustand(item)}")


asyncio.run(main())
