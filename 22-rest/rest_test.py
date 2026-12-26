"""Erste Verbindung zur REST-API: Zustand lesen, Befehl senden, wieder lesen (Kap. 22)."""
import sys
import time
from pathlib import Path

from openhab import Items, OpenHABClient

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mpsmarthome import cli, config  # noqa: E402

p = cli.parser(__doc__)
p.add_argument("--item", default="iMultimedia_Hue_Lampen_Schalter")
args = p.parse_args()
cli.logging_einrichten(args.verbose)

cfg = config.laden()
client = OpenHABClient(url=cfg["openhab"]["url"], token=cfg["openhab"]["token"] or None)
items = Items(client)

t0 = time.perf_counter()
vorher = items.getItemState(args.item)
t1 = time.perf_counter()
neu = "OFF" if str(vorher).strip() == "ON" else "ON"
antwort = items.sendCommand(args.item, neu)
t2 = time.perf_counter()
if isinstance(antwort, dict) and "error" in antwort:
    sys.exit(f"Befehl abgelehnt: {antwort['error']}")
nachher = items.getItemState(args.item)
t3 = time.perf_counter()

print(f"openHAB:  {cfg['openhab']['url']}")
print(f"vorher:   {args.item} = {vorher}   ({(t1 - t0) * 1000:.0f} ms)")
print(f"Befehl:   {neu}   ({(t2 - t1) * 1000:.0f} ms)")
print(f"nachher:  {args.item} = {nachher}   ({(t3 - t2) * 1000:.0f} ms)")
