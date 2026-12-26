"""Landmarken einer Hand ausgeben: Bildkoordinaten und Weltkoordinaten (Kapitel 5)."""
import sys
from pathlib import Path

import cv2

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mpsmarthome import aufgaben, cli  # noqa: E402

SEITE = {"Left": "linke", "Right": "rechte"}
NAMEN = {0: "Handgelenk", 4: "Daumenspitze", 8: "Zeigefingerspitze",
         12: "Mittelfingerspitze", 20: "Kleinfingerspitze"}

p = cli.parser(__doc__)
p.add_argument("bild", nargs="?", default="testdaten/rps/paper/103.jpg")
args = p.parse_args()
cli.logging_einrichten(args.verbose)

bgr = cv2.imread(args.bild)
if bgr is None:
    sys.exit(f"{args.bild} lässt sich nicht lesen")
h, w = bgr.shape[:2]
with aufgaben.haende(modus="bild", anzahl=1) as erkenner:
    ergebnis = erkenner.detect(aufgaben.mp_bild(bgr))

if not ergebnis.hand_landmarks:
    sys.exit("keine Hand gefunden")
seite = ergebnis.handedness[0][0]
print(f"{args.bild} ({w}x{h}): {SEITE[seite.category_name]} Hand, "
      f"Sicherheit {seite.score:.2f}")
print(f"{'Punkt':>21}   {'x':>5} {'y':>5} {'z':>6}  {'px':>4} {'py':>4}"
      f"  {'X/cm':>5} {'Y/cm':>5} {'Z/cm':>5}")
for i, name in NAMEN.items():
    n = ergebnis.hand_landmarks[0][i]          # normiert auf Bildbreite und -höhe
    m = ergebnis.hand_world_landmarks[0][i]    # Meter, Ursprung nahe der Handmitte
    print(f"{i:2d} {name:>18}   {n.x:5.3f} {n.y:5.3f} {n.z:6.3f}  "
          f"{n.x * w:4.0f} {n.y * h:4.0f}  "
          f"{m.x * 100:5.1f} {m.y * 100:5.1f} {m.z * 100:5.1f}")
