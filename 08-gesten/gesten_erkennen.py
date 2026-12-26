"""Eingebaute Gesten des Gesture Recognizer live anzeigen (Kapitel 8).

Erkannt werden: Closed_Fist, Open_Palm, Pointing_Up, Thumb_Down, Thumb_Up, Victory,
ILoveYou und None (keine dieser Gesten).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mpsmarthome import aufgaben, cli, quellen, zeichnen  # noqa: E402

p = cli.parser(__doc__.splitlines()[0])
p.add_argument("--modell", default="gesten", help="gesten oder eigenes Modell")
args = p.parse_args()
cli.logging_einrichten(args.verbose)

quelle = quellen.oeffnen(args.quelle, args.breite, args.hoehe)
modus = "bild" if isinstance(quelle, quellen.OrdnerQuelle) else "video"
with quelle, aufgaben.gesten(modus, modell=args.modell) as erkenner:
    for bild in quellen.begrenzt(quelle, args.max_bilder):
        mp_bild = aufgaben.mp_bild(bild.bgr)
        if modus == "bild":
            r = erkenner.recognize(mp_bild)
        else:
            r = erkenner.recognize_for_video(mp_bild, bild.zeit_ms)
        zeichnen.haende(bild.bgr, r, beschriften=False)
        for i, kandidaten in enumerate(r.gestures):
            g = kandidaten[0]
            print(f"Bild {bild.nummer:3d} Hand {i}: {g.category_name:12s} {g.score:.2f}")
            zeichnen.text(bild.bgr, f"{g.category_name} {g.score:.2f}", i)
        if not cli.fenster(args, "Gesten", bild.bgr):
            break
    cli.aufraeumen(args)
