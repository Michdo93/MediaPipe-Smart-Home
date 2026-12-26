"""Personenzahl je Zone aus openHAB lesen (Kapitel 17)."""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mpsmarthome import config, zonen  # noqa: E402
from mpsmarthome.rest import OpenHAB  # noqa: E402


async def main(pfad="17-zonen/zonen_vtest.yaml"):
    async with OpenHAB.aus_config(config.laden()) as oh:
        for z in zonen.laden(pfad):
            print(f"{z.name:9s} {z.item:24s} {await oh.zustand(z.item)}")
        print(f"{'Summe':9s} {'gMediaPipe_Zonen':24s} {await oh.zustand('gMediaPipe_Zonen')}")


asyncio.run(main(*sys.argv[1:]))
