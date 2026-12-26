"""Prüfen, ob alle Items eines Profils in openHAB existieren (Kapitel 21)."""
import sys
from pathlib import Path

import yaml
from openhab import Items, OpenHABClient

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mpsmarthome import cli, config  # noqa: E402

p = cli.parser(__doc__)
p.add_argument("profil", nargs="?", default="22-rest/profile/wohnzimmer.yaml")
args = p.parse_args()
cli.logging_einrichten(args.verbose)

cfg = config.laden()
oh = cfg["openhab"]
items = Items(OpenHABClient(url=oh["url"], token=oh["token"] or None))
profil = yaml.safe_load(Path(args.profil).read_text(encoding="utf-8"))
namen = sorted({a["item"] for a in profil["gesten"].values()} | set(cfg["items"].values()))
fehlt = 0
for name in namen:
    item = items.getItem(name)
    if isinstance(item, dict) and "error" in item:
        print(f"  FEHLT  {name}")
        fehlt += 1
    else:
        print(f"  ok     {name:34s} {item['type']:8s} {item['state']}")
print(f"{len(namen) - fehlt} von {len(namen)} Items vorhanden")
sys.exit(1 if fehlt else 0)
