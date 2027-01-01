"""Wischgesten und Kreise erkennen (Kapitel 9).

Verfolgt die Handmitte im Laufmodus VIDEO und meldet jede erkannte Bewegung. Nach einer
Meldung wird die Spur geleert, damit dieselbe Bewegung nicht zweimal zählt. Mit
--nur-offen zählt die Hand nur, wenn mindestens vier Finger gestreckt sind.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mpsmarthome import aufgaben, bewegung, cli, handformen, quellen  # noqa: E402

p = cli.parser(__doc__.splitlines()[0])
p.set_defaults(quelle="testdaten/bewegt/wischen_rechts.mp4")
p.add_argument("--nur-offen", action="store_true", help="nur mit offener Hand")
args = p.parse_args()
cli.logging_einrichten(args.verbose)

spur = bewegung.Spur(dauer_ms=1500)
gefunden = 0
with quellen.oeffnen(args.quelle) as quelle, aufgaben.haende("video", anzahl=1) as erkenner:
    for bild in quellen.begrenzt(quelle, args.max_bilder):
        r = erkenner.detect_for_video(aufgaben.mp_bild(bild.bgr), bild.zeit_ms)
        if args.nur_offen and r.hand_landmarks:
            h, w = bild.bgr.shape[:2]
            punkte = handformen.pixel(r.hand_landmarks[0], w, h)
            if len(handformen.gestreckt(punkte)) < 4:
                r.hand_landmarks.clear()            # keine offene Hand: zählt nicht
        if not r.hand_landmarks:
            spur.leeren()                           # Hand weg: Spur beginnt neu
            continue
        gefunden += 1
        spur.hinzu(bild.zeit_ms, *bewegung.handmitte(r.hand_landmarks[0]))
        geste = bewegung.wischen(spur) or bewegung.kreis(spur)
        if geste:
            print(f"Bild {bild.nummer:3d} ({bild.zeit_ms:5d} ms): {geste}")
            spur.leeren()
print(f"{Path(args.quelle).name}: Hand in {gefunden} Bildern ausgewertet")
