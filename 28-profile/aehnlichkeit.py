"""Wie ähnlich sind sich die Gesichter der Testfotos? Matrix der Kosinus-Ähnlichkeiten
(Kapitel 28)."""
import sys
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mpsmarthome import aufgaben, cli, profile  # noqa: E402

p = cli.parser(__doc__.splitlines()[0])
p.set_defaults(quelle="testdaten/samples")
args = p.parse_args()
cli.logging_einrichten(args.verbose)

namen, vektoren = [], []
with aufgaben.gesichter("bild") as finder, aufgaben.merkmale("bild") as einbetter:
    for f in sorted(Path(args.quelle).glob("*.[jp][pn]g")):
        v = profile.gesicht_vektor(cv2.imread(str(f)), finder, einbetter)
        if v is not None:
            namen.append(f.stem[:10])
            vektoren.append(v)
m = np.array(vektoren) @ np.array(vektoren).T
print(" " * 11 + " ".join(f"{n:>10s}" for n in namen))
for n, zeile in zip(namen, m):
    print(f"{n:10s} " + " ".join(f"{x:10.2f}" for x in zeile))
