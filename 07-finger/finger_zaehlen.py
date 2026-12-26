"""Gestreckte Finger zählen – live oder als Auswertung eines Bilderordners (Kapitel 7).

  python3 07-finger/finger_zaehlen.py                       # Webcam
  python3 07-finger/finger_zaehlen.py --auswerten testdaten/rps
"""
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mpsmarthome import aufgaben, cli, handformen, quellen, zeichnen  # noqa: E402

p = cli.parser(__doc__.splitlines()[0])
p.add_argument("--auswerten", metavar="ORDNER", help="Unterordner auswerten statt live")
p.add_argument("--grenze", type=float, default=160.0, help="Winkel für gestreckt (Grad)")
args = p.parse_args()
cli.logging_einrichten(args.verbose)


def zaehlen(erkenner, bgr, modus, zeit_ms=0):
    if modus == "bild":
        r = erkenner.detect(aufgaben.mp_bild(bgr))
    else:
        r = erkenner.detect_for_video(aufgaben.mp_bild(bgr), zeit_ms)
    if not r.hand_landmarks:
        return None, r
    h, w = bgr.shape[:2]
    punkte = handformen.pixel(r.hand_landmarks[0], w, h)
    return handformen.gestreckt(punkte, args.grenze), r


if args.auswerten:
    with aufgaben.haende("bild", anzahl=1) as erkenner:
        for unter in sorted(Path(args.auswerten).iterdir()):
            zahlen = Counter()
            for bild in quellen.OrdnerQuelle(str(unter)):
                finger, _ = zaehlen(erkenner, bild.bgr, "bild")
                zahlen["-" if finger is None else len(finger)] += 1
            reihe = "  ".join(f"{k}:{zahlen[k]:3d}" for k in ["-", 0, 1, 2, 3, 4, 5])
            print(f"{unter.name:9s} {reihe}")
    sys.exit()

with quellen.oeffnen(args.quelle, args.breite, args.hoehe) as quelle, \
        aufgaben.haende("video", anzahl=1) as erkenner:
    for bild in quellen.begrenzt(quelle, args.max_bilder):
        finger, r = zaehlen(erkenner, bild.bgr, "video", bild.zeit_ms)
        zeichnen.haende(bild.bgr, r, beschriften=False)
        if finger is not None:
            zeichnen.text(bild.bgr, f"{len(finger)} Finger: {' '.join(finger)}")
            print(f"Bild {bild.nummer:3d}: {len(finger)} {finger}")
        if not cli.fenster(args, "Finger", bild.bgr):
            break
    cli.aufraeumen(args)
