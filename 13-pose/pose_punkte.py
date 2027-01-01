"""Die 33 Landmarken einer Pose: Bild- und Weltkoordinaten, Sichtbarkeit (Kapitel 13).

Gibt für ein Foto ausgewählte Punkte aus. Bildkoordinaten sind Anteile der Bildgröße,
Weltkoordinaten Meter mit dem Ursprung zwischen den Hüften.
"""
import argparse
import sys
from pathlib import Path

import cv2

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mpsmarthome import aufgaben, cli, koerper, zeichnen  # noqa: E402

AUSWAHL = ["Nase", "Schulter L", "Schulter R", "Handgelenk L", "Handgelenk R",
           "Hüfte L", "Hüfte R", "Knöchel L", "Knöchel R"]

p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
p.add_argument("bild", nargs="?", default="testdaten/samples/pose.jpg")
p.add_argument("--bild-speichern")
args = p.parse_args()
cli.logging_einrichten()

bgr = cv2.imread(args.bild)
with aufgaben.pose("bild") as erkenner:
    r = erkenner.detect(aufgaben.mp_bild(bgr))
if not r.pose_landmarks:
    sys.exit("keine Pose gefunden")
bild, welt = r.pose_landmarks[0], r.pose_world_landmarks[0]
print(f"{'Punkt':14s} {'x':>5s} {'y':>5s} {'sichtbar':>8s}   "
      f"{'X (m)':>6s} {'Y (m)':>6s} {'Z (m)':>6s}")
for name in AUSWAHL:
    b, w = bild[koerper.P[name]], welt[koerper.P[name]]
    print(f"{name:14s} {b.x:5.2f} {b.y:5.2f} {b.visibility:8.2f}   "
          f"{w.x:+6.2f} {w.y:+6.2f} {w.z:+6.2f}")
breite = abs(welt[koerper.P["Schulter L"]].x - welt[koerper.P["Schulter R"]].x)
hoehe = welt[koerper.P["Knöchel L"]].y - welt[koerper.P["Nase"]].y
print(f"Schulterbreite {breite:.2f} m, Nase bis Knöchel {hoehe:.2f} m")
if args.bild_speichern:
    zeichnen.pose(bgr, r)
    cv2.imwrite(args.bild_speichern, bgr)
