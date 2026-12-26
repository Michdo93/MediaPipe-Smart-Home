"""Zwei Kameras melden ihre Personenzahl, openHAB bildet die Summe (Kapitel 19)."""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mpsmarthome import config  # noqa: E402
from mpsmarthome.rest import OpenHAB  # noqa: E402


async def main():
    async with OpenHAB.aus_config(config.laden()) as oh:
        for wohnzimmer, flur in ((2, 0), (2, 1), (0, 1)):
            await oh.setzen("iMediaPipe_Wohnzimmer_Personen", wohnzimmer)
            await oh.setzen("iMediaPipe_Flur_Personen", flur)
            await asyncio.sleep(0.5)
            print(f"Wohnzimmer {wohnzimmer}, Flur {flur} -> gMediaPipe_Personen = "
                  f"{await oh.zustand('gMediaPipe_Personen')}")


asyncio.run(main())
