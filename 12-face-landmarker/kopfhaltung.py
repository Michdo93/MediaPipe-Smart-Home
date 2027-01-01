"""Kopfhaltung und Mimik je Bild: Winkel, Lächeln, Augen, Mund (Kapitel 12)."""
import sys
from pathlib import Path

import cv2

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mpsmarthome import aufgaben, cli, kopf, quellen  # noqa: E402

p = cli.parser(__doc__.splitlines()[0])
p.set_defaults(quelle="testdaten/samples")
p.add_argument("--spiegeln", action="store_true", help="Bilder vorher spiegeln")
args = p.parse_args()
cli.logging_einrichten(args.verbose)

print(f"{'Bild':20s} {'Gieren':>7s} {'Nicken':>7s} {'Neigen':>7s} "
      f"{'Lächeln':>8s} {'Augen zu':>8s} {'Mund auf':>8s}")
with quellen.oeffnen(args.quelle) as quelle, aufgaben.gesichtspunkte("bild") as erkenner:
    for bild in quellen.begrenzt(quelle, args.max_bilder):
        bgr = cv2.flip(bild.bgr, 1) if args.spiegeln else bild.bgr
        r = erkenner.detect(aufgaben.mp_bild(bgr))
        name = Path(bild.name).name
        if not r.face_landmarks:
            print(f"{name:20s} kein Gesicht")
            continue
        g, n, s = kopf.kopfwinkel(r.facial_transformation_matrixes[0])
        f = kopf.formen(r.face_blendshapes[0])
        print(f"{name:20s} {g:+6.1f}° {n:+6.1f}° {s:+6.1f}° {kopf.laecheln(f):8.2f} "
              f"{kopf.augen_zu(f):8.2f} {f['jawOpen']:8.2f}")
