"""Mimik im Video: Kopfhaltung je Sekunde, Lidschläge und Lächeln (Kapitel 12).

Ein Lidschlag ist ein Wechsel von offenen zu geschlossenen Augen (Blendshapes
eyeBlink über `--zu`) und zurück.
"""
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mpsmarthome import aufgaben, cli, kopf, quellen  # noqa: E402

p = cli.parser(__doc__.splitlines()[0])
p.set_defaults(quelle="testdaten/samples/gesture_video.mp4")
p.add_argument("--zu", type=float, default=0.5, help="ab hier gelten die Augen als zu")
args = p.parse_args()
cli.logging_einrichten(args.verbose)

sekunde, werte, lidschlaege, zu = 0, [], 0, False


def ausgeben():
    if werte:
        g, n, lae = (statistics.mean(w[i] for w in werte) for i in range(3))
        print(f"Sekunde {sekunde}: Gieren {g:+5.1f}°  Nicken {n:+5.1f}°  "
              f"Lächeln {lae:.2f}  Lidschläge bisher {lidschlaege}")


with quellen.oeffnen(args.quelle) as quelle, \
        aufgaben.gesichtspunkte("video") as erkenner:
    for bild in quellen.begrenzt(quelle, args.max_bilder):
        if bild.zeit_ms // 1000 != sekunde:
            ausgeben()
            sekunde, werte = bild.zeit_ms // 1000, []
        r = erkenner.detect_for_video(aufgaben.mp_bild(bild.bgr), bild.zeit_ms)
        if not r.face_landmarks:
            continue
        g, n, _ = kopf.kopfwinkel(r.facial_transformation_matrixes[0])
        f = kopf.formen(r.face_blendshapes[0])
        werte.append((g, n, kopf.laecheln(f)))
        if not zu and kopf.augen_zu(f) > args.zu:
            zu = True
        elif zu and kopf.augen_zu(f) < args.zu - 0.1:      # Hysterese
            zu = False
            lidschlaege += 1
ausgeben()
