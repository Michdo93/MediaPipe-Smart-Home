"""Schritte zählen: Abstand der Knöchel einer verfolgten Person (Kapitel 15).

Der Object Detector findet die Personen, die größte (bzw. die zuletzt verfolgte)
wird ausgeschnitten und ihre Pose bestimmt. Bei jedem Schritt gehen die Füße
auseinander und wieder zusammen. Springt der Rahmen weit, beginnt eine neue Spur.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mpsmarthome import aufgaben, cli, koerper, quellen  # noqa: E402
from mpsmarthome.ausschnitt import ausschnitt  # noqa: E402
from mpsmarthome.zaehler import Wiederholungen  # noqa: E402

p = cli.parser(__doc__.splitlines()[0])
p.set_defaults(quelle="testdaten/vtest.avi")
p.add_argument("--min-hoehe", type=int, default=100, help="Personen ab dieser Höhe (px)")
p.add_argument("--csv", help="Verlauf (Bild, Abstand, Zähler) als CSV speichern")
args = p.parse_args()
verlauf = open(args.csv, "w") if args.csv else None
cli.logging_einrichten(args.verbose)


def knoechelabstand(welt) -> float:
    a, b = welt[koerper.P["Knöchel L"]], welt[koerper.P["Knöchel R"]]
    return math.hypot(a.x - b.x, a.z - b.z)          # waagerecht, in Metern


spur, zaehler, start = None, None, 0


def spur_ende(bild_nr):
    if zaehler and bild_nr - start >= 10:
        print(f"Spur Bild {start:3d}-{bild_nr - 1:3d}: {zaehler.anzahl:2d} Schritte")


with quellen.oeffnen(args.quelle) as quelle, aufgaben.objekte("video") as finder, \
        aufgaben.pose("bild") as pose:
    for bild in quellen.begrenzt(quelle, args.max_bilder):
        r = finder.detect_for_video(aufgaben.mp_bild(bild.bgr), bild.zeit_ms)
        gross = [d.bounding_box for d in r.detections
                 if d.bounding_box.height >= args.min_hoehe]
        if spur and gross:
            gross.sort(key=lambda b: abs(b.origin_x - spur[0]) + abs(b.origin_y - spur[1]))
        else:
            gross.sort(key=lambda b: -b.height)
        if not gross or (spur and abs(gross[0].origin_x - spur[0]) > 60):
            spur_ende(bild.nummer)                    # Person weg oder Sprung
            spur, zaehler = None, None
            if not gross:
                continue
        box = gross[0]
        if spur is None:
            zaehler, start = Wiederholungen(hoch=0.40, tief=0.25), bild.nummer
        spur = (box.origin_x, box.origin_y)
        teil, _ = ausschnitt(bild.bgr, box)
        rp = pose.detect(aufgaben.mp_bild(teil))
        if rp.pose_world_landmarks:
            abstand = knoechelabstand(rp.pose_world_landmarks[0])
            zaehler(abstand, bild.zeit_ms)
            if verlauf:
                verlauf.write(f"{bild.nummer},{abstand:.3f},{zaehler.anzahl},{start}\n")
    spur_ende(bild.nummer + 1)
