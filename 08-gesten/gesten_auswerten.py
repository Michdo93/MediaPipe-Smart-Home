"""Eingebaute Gesten auf einem Bilderordner auswerten (Kapitel 8): Welche Geste meldet
der Gesture Recognizer für die Bilder jedes Unterordners, und wie sicher ist er?"""
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mpsmarthome import aufgaben, cli, quellen  # noqa: E402

p = cli.parser(__doc__.splitlines()[0])
p.add_argument("ordner", nargs="?", default="testdaten/rps")
p.add_argument("--modell", default="gesten")
args = p.parse_args()
cli.logging_einrichten(args.verbose)

with aufgaben.gesten("bild", anzahl=1, modell=args.modell) as erkenner:
    for unter in sorted(Path(args.ordner).iterdir()):
        zaehler, sicherheit = Counter(), defaultdict(list)
        for bild in quellen.OrdnerQuelle(str(unter)):
            r = erkenner.recognize(aufgaben.mp_bild(bild.bgr))
            if not r.gestures:
                zaehler["(keine Hand)"] += 1
                continue
            g = r.gestures[0][0]
            zaehler[g.category_name] += 1
            sicherheit[g.category_name].append(g.score)
        teile = []
        for name, anzahl in zaehler.most_common(3):
            mittel = f" ({statistics.mean(sicherheit[name]):.2f})" if sicherheit[name] else ""
            teile.append(f"{name} {anzahl}{mittel}")
        rest = sum(zaehler.values()) - sum(a for _, a in zaehler.most_common(3))
        print(f"{unter.name:9s} " + ", ".join(teile) + (f", Rest {rest}" if rest else ""))
