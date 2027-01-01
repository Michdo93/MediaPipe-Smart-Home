"""Haltung je Bild: Merkmale und Ergebnis (Kapitel 14).

Mit --drehen 90 werden die Bilder vorher gedreht – so entsteht aus einem stehenden
Menschen ein liegender, um die Regel für "liegen" zu prüfen.
"""
import sys
from pathlib import Path

import cv2

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mpsmarthome import aufgaben, cli, haltung, quellen  # noqa: E402

p = cli.parser(__doc__.splitlines()[0])
p.set_defaults(quelle="testdaten/samples")
p.add_argument("--drehen", type=int, choices=(0, 90), default=0)
args = p.parse_args()
cli.logging_einrichten(args.verbose)

print(f"{'Bild':20s} {'Rumpf':>6s} {'Knie':>5s} {'Hüfte':>6s}  Haltung")
with quellen.oeffnen(args.quelle) as quelle, aufgaben.pose("bild") as erkenner:
    for bild in quellen.begrenzt(quelle, args.max_bilder):
        bgr = cv2.rotate(bild.bgr, cv2.ROTATE_90_CLOCKWISE) if args.drehen else bild.bgr
        r = erkenner.detect(aufgaben.mp_bild(bgr))
        name = Path(bild.name).name
        if not r.pose_landmarks:
            print(f"{name:20s} keine Pose")
            continue
        m = haltung.merkmale(r.pose_world_landmarks[0], r.pose_landmarks[0])
        print(f"{name:20s} {m.rumpf:5.0f}° {m.knie:4.0f}° {m.huefte:5.0f}°  "
              f"{haltung.haltung(m)}")
