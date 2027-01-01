"""Tiefe an Landmarken: Test mit einem erzeugten Tiefenbild (Anhang A).

Ohne Tiefenkamera wird ein Tiefenbild gebaut, dessen Werte bekannt sind: Wand in
3,0 m, die Person aus pose.jpg (Maske des Selfie Segmenter) in 2,2 m, dazu Löcher
(Wert 0) wie bei echten Sensoren. Für die Pose werden Tiefe und 3D-Punkt bestimmt.
"""
import sys
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mpsmarthome import aufgaben, cli, koerper, tiefe  # noqa: E402

cli.logging_einrichten()
bgr = cv2.imread("testdaten/samples/pose.jpg")
h, w = bgr.shape[:2]
with aufgaben.maske("bild") as seg, aufgaben.pose("bild") as pose:
    maske = np.squeeze(seg.segment(aufgaben.mp_bild(bgr)).confidence_masks[0].numpy_view())
    r = pose.detect(aufgaben.mp_bild(bgr))

tiefe_mm = np.full((h, w), 3000, np.uint16)          # Wand
tiefe_mm[maske > 0.5] = 2200                         # Person
rng = np.random.default_rng(1)
tiefe_mm[rng.random((h, w)) < 0.15] = 0              # 15 % Löcher
kamera = tiefe.Kamera(fx=0.9 * w, fy=0.9 * w, cx=w / 2, cy=h / 2)

print(f"Tiefenbild {w}x{h}, {np.mean(tiefe_mm == 0):.0%} Löcher")
for name in ("Nase", "Schulter L", "Handgelenk R", "Hüfte L", "Knöchel R"):
    lm = r.pose_landmarks[0][koerper.P[name]]
    z = tiefe.tiefe_an(lm, tiefe_mm)
    x, y, z = tiefe.punkt_3d(lm, z, kamera, w, h)
    print(f"{name:13s} Tiefe {z:.2f} m  ->  X {x:+.2f} m  Y {y:+.2f} m  Z {z:.2f} m")
s_l = r.pose_landmarks[0][koerper.P["Schulter L"]]
s_r = r.pose_landmarks[0][koerper.P["Schulter R"]]
a = np.array(tiefe.punkt_3d(s_l, tiefe.tiefe_an(s_l, tiefe_mm), kamera, w, h))
b = np.array(tiefe.punkt_3d(s_r, tiefe.tiefe_an(s_r, tiefe_mm), kamera, w, h))
print(f"Schulterbreite aus der Tiefe: {np.linalg.norm(a - b):.2f} m")
