"""Eingebautes und eigenes Gestenmodell auf denselben Bildern vergleichen (Kapitel 10).

Zählt je Ordner (= tatsächliche Geste), welche Geste der Gesture Recognizer meldet.
Achtung: Die Ordner enthalten auch die Trainingsbilder des eigenen Modells.
"""
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mpsmarthome import aufgaben, cli, quellen  # noqa: E402

p = cli.parser(__doc__.splitlines()[0])
p.set_defaults(quelle="testdaten/rps")
p.add_argument("--modell", default="models/eigene_gesten.task")
args = p.parse_args()
cli.logging_einrichten(args.verbose)

for name, modell in (("eingebaut", "gesten"), ("eigenes", args.modell)):
    print(f"Modell {name}:")
    with aufgaben.gesten("bild", anzahl=1, modell=modell) as erkenner:
        for ordner in sorted(Path(args.quelle).iterdir()):
            zaehler = Counter()
            with quellen.oeffnen(str(ordner)) as quelle:
                for bild in quelle:
                    r = erkenner.recognize(aufgaben.mp_bild(bild.bgr))
                    zaehler[r.gestures[0][0].category_name if r.gestures else "-"] += 1
            treffer = ", ".join(f"{k} {v}" for k, v in zaehler.most_common(4))
            print(f"  {ordner.name:9s} {sum(zaehler.values()):3d} Bilder: {treffer}")
