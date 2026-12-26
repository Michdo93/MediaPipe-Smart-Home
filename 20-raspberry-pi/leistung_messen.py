"""Rechenzeit aller Tasks auf diesem Rechner messen (Kapitel 20).

Jede Task wertet dieselben 100 Bilder im Laufmodus VIDEO aus; gemessen wird die Zeit je
Bild (Median und 95-%-Wert, das erste Bild nicht mitgezählt) und die daraus folgende
höchste Bildrate.
"""
import platform
import statistics
import sys
import time
from pathlib import Path

import cv2

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mpsmarthome import aufgaben, cli, quellen  # noqa: E402

p = cli.parser(__doc__.splitlines()[0])
p.set_defaults(quelle="testdaten/vtest.avi", max_bilder=100)
p.add_argument("--groesse", type=int, default=640, help="Bildbreite vor der Auswertung")
args = p.parse_args()
cli.logging_einrichten(args.verbose)

bilder = []
with quellen.oeffnen(args.quelle) as quelle:
    for bild in quellen.begrenzt(quelle, args.max_bilder):
        h, w = bild.bgr.shape[:2]
        bgr = cv2.resize(bild.bgr, (args.groesse, int(h * args.groesse / w)))
        bilder.append((aufgaben.mp_bild(bgr), bild.zeit_ms))

AUFGABEN = [
    ("Hand Landmarker", lambda: aufgaben.haende("video", 1), "detect_for_video"),
    ("Gesture Recognizer", lambda: aufgaben.gesten("video", 1), "recognize_for_video"),
    ("Pose lite", lambda: aufgaben.pose("video", modell="pose_lite"), "detect_for_video"),
    ("Pose full", lambda: aufgaben.pose("video", modell="pose_full"), "detect_for_video"),
    ("Face Detector", lambda: aufgaben.gesichter("video"), "detect_for_video"),
    ("Face Landmarker", lambda: aufgaben.gesichtspunkte("video"), "detect_for_video"),
    ("Object Detector", lambda: aufgaben.objekte("video"), "detect_for_video"),
    ("Selfie Segmenter", lambda: aufgaben.maske("video"), "segment_for_video"),
]

h = bilder[0][0].height
print(f"{platform.node()} {platform.machine()}, {len(bilder)} Bilder {args.groesse}x{h}")
print(f"{'Task':20s} {'Median':>8s} {'95 %':>8s} {'max. Bilder/s':>14s}")
for name, erzeugen, methode in AUFGABEN:
    with erzeugen() as erkenner:
        aufruf = getattr(erkenner, methode)
        zeiten = []
        for mp_bild, zeit_ms in bilder:
            t = time.perf_counter()
            aufruf(mp_bild, zeit_ms)
            zeiten.append((time.perf_counter() - t) * 1000)
    zeiten = sorted(zeiten[1:])
    median = statistics.median(zeiten)
    p95 = zeiten[int(len(zeiten) * 0.95)]
    print(f"{name:20s} {median:6.1f} ms {p95:6.1f} ms {1000 / median:12.0f}")
