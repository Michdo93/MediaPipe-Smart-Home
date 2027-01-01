"""Schaut jemand zur Kamera? Kopfdrehung aus den Schlüsselpunkten (Kapitel 11).

Liegt die Nasenspitze mittig zwischen den Augen, ist das Gesicht der Kamera zugewandt.
Die Abweichung, geteilt durch den Augenabstand, ist ein einfaches Maß für die Drehung:
0 = frontal, etwa ±0,5 = deutlich zur Seite. Ausgabe als Zusammenfassung je Sekunde.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mpsmarthome import aufgaben, cli, quellen  # noqa: E402


def drehung(d) -> float:
    auge_r, auge_l, nase = d.keypoints[0], d.keypoints[1], d.keypoints[2]
    mitte = (auge_r.x + auge_l.x) / 2
    abstand = abs(auge_l.x - auge_r.x) or 1e-6
    return (nase.x - mitte) / abstand


p = cli.parser(__doc__.splitlines()[0])
p.set_defaults(quelle="testdaten/samples/gesture_video.mp4")
p.add_argument("--grenze", type=float, default=0.25, help="ab hier 'zur Seite'")
args = p.parse_args()
cli.logging_einrichten(args.verbose)

sekunde, werte, ohne = 0, [], 0
with quellen.oeffnen(args.quelle) as quelle, aufgaben.gesichter("video") as finder:
    for bild in quellen.begrenzt(quelle, args.max_bilder):
        if bild.zeit_ms // 1000 != sekunde:
            if werte or ohne:
                mittel = sum(werte) / len(werte) if werte else float("nan")
                blick = ("zur Kamera" if abs(mittel) < args.grenze else "zur Seite") \
                    if werte else "kein Gesicht"
                print(f"Sekunde {sekunde}: {len(werte):2d} Bilder mit Gesicht, "
                      f"{ohne:2d} ohne, Drehung {mittel:+.2f} -> {blick}")
            sekunde, werte, ohne = bild.zeit_ms // 1000, [], 0
        r = finder.detect_for_video(aufgaben.mp_bild(bild.bgr), bild.zeit_ms)
        if r.detections:
            werte.append(drehung(r.detections[0]))
        else:
            ohne += 1
