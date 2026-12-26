"""Installation prüfen: Python, OpenCV, MediaPipe und alle Modelle (Kapitel 3)."""
import platform
import sys

import cv2
import mediapipe as mp

sys.path.insert(0, ".")
from mpsmarthome.modelle import MODELLE, pfad  # noqa: E402

print(f"Python    {platform.python_version()} ({platform.machine()})")
print(f"OpenCV    {cv2.__version__}")
print(f"MediaPipe {mp.__version__}")
fehlt = 0
for name, (_, kapitel) in MODELLE.items():
    try:
        datei = pfad(name)
        print(f"  {name:15s} Kap. {kapitel:2d}  {datei.name:32s} "
              f"{datei.stat().st_size / 1e6:5.1f} MB")
    except FileNotFoundError:
        print(f"  {name:15s} Kap. {kapitel:2d}  FEHLT")
        fehlt += 1
print("Alles bereit." if not fehlt else f"{fehlt} Modell(e) fehlen.")
sys.exit(1 if fehlt else 0)
