"""Rechenzeit aller Tasks auf diesem Rechner messen (Kapitel 20).

Jede Task wertet 100 Bilder einer passenden Quelle im Laufmodus VIDEO aus – Hände ein
Handvideo, Gesichter ein Gesichtsvideo, Personen vtest.avi –, denn ein Task ohne Treffer
rechnet weniger. Gemessen wird die Zeit je Bild (Median und 95-%-Wert, das erste Bild
nicht mitgezählt), die höchste Bildrate und wie oft etwas gefunden wurde.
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
p.set_defaults(max_bilder=100)
p.add_argument("--groesse", type=int, default=640, help="Bildbreite vor der Auswertung")
args = p.parse_args()
cli.logging_einrichten(args.verbose)

HAENDE = "testdaten/samples/hand_video.mp4"
GESICHT = "testdaten/samples/gesture_video.mp4"
PERSONEN = "testdaten/vtest.avi"
_cache = {}


def bilder_aus(pfad):
    """Die ersten max_bilder Bilder einer Quelle, auf --groesse skaliert (einmal laden)."""
    if pfad not in _cache:
        liste = []
        with quellen.oeffnen(pfad) as quelle:
            for bild in quellen.begrenzt(quelle, args.max_bilder):
                h, w = bild.bgr.shape[:2]
                bgr = cv2.resize(bild.bgr, (args.groesse, int(h * args.groesse / w)))
                liste.append((aufgaben.mp_bild(bgr), bild.zeit_ms))
        _cache[pfad] = liste
    return _cache[pfad]


def treffer(r) -> bool:
    for feld in ("hand_landmarks", "pose_landmarks", "detections", "face_landmarks",
                 "confidence_masks"):
        if getattr(r, feld, None):
            return True
    return False


AUFGABEN = [
    ("Hand Landmarker", lambda: aufgaben.haende("video", 1), "detect_for_video", HAENDE),
    ("Gesture Recognizer", lambda: aufgaben.gesten("video", 1), "recognize_for_video",
     HAENDE),
    ("Pose lite", lambda: aufgaben.pose("video", modell="pose_lite"), "detect_for_video",
     GESICHT),
    ("Pose full", lambda: aufgaben.pose("video", modell="pose_full"), "detect_for_video",
     GESICHT),
    ("Face Detector", lambda: aufgaben.gesichter("video"), "detect_for_video", GESICHT),
    ("Face Landmarker", lambda: aufgaben.gesichtspunkte("video"), "detect_for_video",
     GESICHT),
    ("Object Detector", lambda: aufgaben.objekte("video"), "detect_for_video", PERSONEN),
    ("Selfie Segmenter", lambda: aufgaben.maske("video"), "segment_for_video", GESICHT),
]

def rechner() -> str:
    """Modell des Raspberry Pi bzw. Name des Prozessors."""
    try:
        return Path("/proc/device-tree/model").read_text().strip("\x00\n")
    except OSError:
        pass
    try:
        for zeile in Path("/proc/cpuinfo").read_text().splitlines():
            if zeile.startswith("model name"):
                return zeile.split(":", 1)[1].strip()
    except OSError:
        pass
    return platform.processor() or platform.machine()


print(f"{rechner()} ({platform.machine()}), "
      f"{args.max_bilder} Bilder je Task, Breite {args.groesse} Pixel")
print(f"{'Task':20s} {'Median':>8s} {'95 %':>8s} {'Bilder/s':>9s} {'Treffer':>8s}")
for name, erzeugen, methode, pfad in AUFGABEN:
    bilder = bilder_aus(pfad)
    with erzeugen() as erkenner:
        aufruf = getattr(erkenner, methode)
        zeiten, gefunden = [], 0
        for mp_bild, zeit_ms in bilder:
            t = time.perf_counter()
            r = aufruf(mp_bild, zeit_ms)
            zeiten.append((time.perf_counter() - t) * 1000)
            gefunden += treffer(r)
    zeiten = sorted(zeiten[1:])
    median = statistics.median(zeiten)
    p95 = zeiten[int(len(zeiten) * 0.95)]
    print(f"{name:20s} {median:6.1f} ms {p95:6.1f} ms {1000 / median:9.0f} "
          f"{gefunden:4d}/{len(bilder)}")
