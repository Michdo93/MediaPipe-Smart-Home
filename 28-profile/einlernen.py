"""Bewohner einlernen: je Person ein Ordner mit ein paar Fotos (Kapitel 28).

  personen/
    anna/  foto1.jpg foto2.jpg ...
    ben/   ...

Speichert je Person einen gemittelten Merkmalsvektor in models/personen.npz – nur
Zahlen, keine Bilder. Die Fotos können danach gelöscht werden.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mpsmarthome import aufgaben, cli, profile  # noqa: E402

p = cli.parser(__doc__.splitlines()[0])
p.add_argument("ordner")
p.add_argument("--ziel", default="models/personen.npz")
args = p.parse_args()
cli.logging_einrichten(args.verbose)

with aufgaben.gesichter("bild") as finder, aufgaben.merkmale("bild") as einbetter:
    personen = profile.ordner_einlesen(args.ordner, finder, einbetter)
profile.speichern(args.ziel, personen)
for name, v in personen.items():
    print(f"{name:12s} Vektor mit {len(v)} Werten")
print(f"gespeichert: {args.ziel}")
