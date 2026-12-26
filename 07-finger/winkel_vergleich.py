"""Fingerwinkel aus Bild- und aus Weltkoordinaten vergleichen (Kapitel 7).
Ausgegeben wird der Median je Finger und Handform des Testdatensatzes."""
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mpsmarthome import aufgaben, cli, handformen, quellen  # noqa: E402

p = cli.parser(__doc__.splitlines()[0])
p.add_argument("ordner", nargs="?", default="testdaten/rps")
args = p.parse_args()
cli.logging_einrichten(args.verbose)

kopf = "".join(f"{n:>8s}" for n in handformen.FINGER)
print(f"{'Handform':9s} {'Koordinaten':12s}" + kopf)
with aufgaben.haende("bild", anzahl=1) as erkenner:
    for form in ("paper", "scissors", "rock"):
        bild_w = {n: [] for n in handformen.FINGER}
        welt_w = {n: [] for n in handformen.FINGER}
        for bild in quellen.OrdnerQuelle(str(Path(args.ordner) / form)):
            r = erkenner.detect(aufgaben.mp_bild(bild.bgr))
            if not r.hand_landmarks:
                continue
            h, w = bild.bgr.shape[:2]
            punkte = handformen.pixel(r.hand_landmarks[0], w, h)
            for n, v in handformen.fingerwinkel(punkte).items():
                bild_w[n].append(v)
            for n, v in handformen.fingerwinkel(r.hand_world_landmarks[0]).items():
                welt_w[n].append(v)
        for name, werte in (("Bild", bild_w), ("Welt", welt_w)):
            print(f"{form:9s} {name:12s}"
                  + "".join(f"{statistics.median(v):7.0f}°" for v in werte.values()))
