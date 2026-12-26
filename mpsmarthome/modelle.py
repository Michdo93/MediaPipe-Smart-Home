"""Modelldateien der MediaPipe Tasks (Kapitel 3).

Die Modelle liegen in models/ und werden mit 03-installation/modelle_laden.sh geladen.
"""
from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
MODELLORDNER = REPO / "models"
BASIS = "https://storage.googleapis.com/mediapipe-models"

# Kurzname -> (Pfad unter BASIS, Kapitel)
MODELLE = {
    "haende":   ("hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task", 6),
    "gesten":   ("gesture_recognizer/gesture_recognizer/float16/latest/"
                 "gesture_recognizer.task", 8),
    "gesicht":  ("face_detector/blaze_face_short_range/float16/latest/"
                 "blaze_face_short_range.tflite", 11),
    "gesichtspunkte": ("face_landmarker/face_landmarker/float16/latest/"
                       "face_landmarker.task", 12),
    "pose_lite": ("pose_landmarker/pose_landmarker_lite/float16/latest/"
                  "pose_landmarker_lite.task", 13),
    "pose_full": ("pose_landmarker/pose_landmarker_full/float16/latest/"
                  "pose_landmarker_full.task", 13),
    "objekte":  ("object_detector/efficientdet_lite0/int8/latest/"
                 "efficientdet_lite0.tflite", 16),
    "maske":    ("image_segmenter/selfie_segmenter/float16/latest/"
                 "selfie_segmenter.tflite", 16),
    "merkmale": ("image_embedder/mobilenet_v3_small/float32/latest/"
                 "mobilenet_v3_small.tflite", 28),
}


def pfad(name: str) -> Path:
    """Pfad zur Modelldatei; bricht mit klarer Meldung ab, wenn sie fehlt."""
    if name not in MODELLE:
        raise KeyError(f"unbekanntes Modell {name!r}, bekannt: {', '.join(MODELLE)}")
    datei = MODELLORDNER / Path(MODELLE[name][0]).name
    if not datei.exists():
        raise FileNotFoundError(
            f"models/{datei.name} fehlt – bitte zuerst 03-installation/modelle_laden.sh "
            "ausführen")
    return datei


def url(name: str) -> str:
    return f"{BASIS}/{MODELLE[name][0]}"


if __name__ == "__main__":
    # Liste für modelle_laden.sh: URL und Zieldatei je Zeile
    for _name, (_pfad, _kap) in MODELLE.items():
        print(url(_name), (MODELLORDNER / Path(_pfad).name).relative_to(REPO))
