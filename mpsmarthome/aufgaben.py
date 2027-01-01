"""MediaPipe Tasks einheitlich erzeugen (ab Kapitel 5).

  with aufgaben.haende(modus="video", anzahl=2) as erkenner:
      ergebnis = erkenner.detect_for_video(aufgaben.mp_bild(bild.bgr), bild.zeit_ms)
"""
from __future__ import annotations

from typing import Callable, Optional

import cv2
import mediapipe as mp
from mediapipe.tasks import python as mpt
from mediapipe.tasks.python import vision

from .modelle import pfad

MODI = {"bild": vision.RunningMode.IMAGE,
        "video": vision.RunningMode.VIDEO,
        "live": vision.RunningMode.LIVE_STREAM}


def mp_bild(bgr) -> mp.Image:
    """OpenCV-Bild (BGR, auch Graustufen) in ein mp.Image mit drei Kanälen (RGB)."""
    if bgr.ndim == 2:
        rgb = cv2.cvtColor(bgr, cv2.COLOR_GRAY2RGB)
    elif bgr.shape[2] == 4:
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGRA2RGB)
    else:
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    return mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)


def _basis(modell: str) -> mpt.BaseOptions:
    """Name aus modelle.MODELLE oder direkt ein Pfad zu einer .task/.tflite-Datei."""
    if modell.endswith((".task", ".tflite")):
        return mpt.BaseOptions(model_asset_path=modell)
    return mpt.BaseOptions(model_asset_path=str(pfad(modell)))


def _live(modus: str, rueckruf: Optional[Callable]) -> dict:
    if modus == "live":
        if rueckruf is None:
            raise ValueError("Laufmodus live braucht einen Rückruf (result_callback)")
        return {"result_callback": rueckruf}
    return {}


def haende(modus: str = "bild", anzahl: int = 2, min_sicherheit: float = 0.5,
           rueckruf: Optional[Callable] = None) -> vision.HandLandmarker:
    o = vision.HandLandmarkerOptions(
        base_options=_basis("haende"), running_mode=MODI[modus], num_hands=anzahl,
        min_hand_detection_confidence=min_sicherheit,
        min_hand_presence_confidence=min_sicherheit,
        min_tracking_confidence=min_sicherheit, **_live(modus, rueckruf))
    return vision.HandLandmarker.create_from_options(o)


def gesten(modus: str = "bild", anzahl: int = 2, modell: str = "gesten",
           rueckruf: Optional[Callable] = None) -> vision.GestureRecognizer:
    o = vision.GestureRecognizerOptions(
        base_options=_basis(modell), running_mode=MODI[modus], num_hands=anzahl,
        **_live(modus, rueckruf))
    return vision.GestureRecognizer.create_from_options(o)


def pose(modus: str = "bild", anzahl: int = 1, modell: str = "pose_full",
         rueckruf: Optional[Callable] = None) -> vision.PoseLandmarker:
    o = vision.PoseLandmarkerOptions(
        base_options=_basis(modell), running_mode=MODI[modus], num_poses=anzahl,
        **_live(modus, rueckruf))
    return vision.PoseLandmarker.create_from_options(o)


def gesichter(modus: str = "bild", min_sicherheit: float = 0.5,
              rueckruf: Optional[Callable] = None) -> vision.FaceDetector:
    o = vision.FaceDetectorOptions(
        base_options=_basis("gesicht"), running_mode=MODI[modus],
        min_detection_confidence=min_sicherheit, **_live(modus, rueckruf))
    return vision.FaceDetector.create_from_options(o)


def gesichtspunkte(modus: str = "bild", anzahl: int = 1, blendshapes: bool = True,
                   rueckruf: Optional[Callable] = None) -> vision.FaceLandmarker:
    o = vision.FaceLandmarkerOptions(
        base_options=_basis("gesichtspunkte"), running_mode=MODI[modus], num_faces=anzahl,
        output_face_blendshapes=blendshapes,
        output_facial_transformation_matrixes=True, **_live(modus, rueckruf))
    return vision.FaceLandmarker.create_from_options(o)


def objekte(modus: str = "bild", min_sicherheit: float = 0.4, klassen=("person",),
            rueckruf: Optional[Callable] = None) -> vision.ObjectDetector:
    o = vision.ObjectDetectorOptions(
        base_options=_basis("objekte"), running_mode=MODI[modus],
        score_threshold=min_sicherheit, category_allowlist=list(klassen),
        **_live(modus, rueckruf))
    return vision.ObjectDetector.create_from_options(o)


def maske(modus: str = "bild", rueckruf: Optional[Callable] = None) -> vision.ImageSegmenter:
    """Selfie-Segmenter: je Pixel Person (Wert nahe 1) oder Hintergrund."""
    o = vision.ImageSegmenterOptions(
        base_options=_basis("maske"), running_mode=MODI[modus],
        output_confidence_masks=True, output_category_mask=False, **_live(modus, rueckruf))
    return vision.ImageSegmenter.create_from_options(o)


def merkmale(modus: str = "bild") -> vision.ImageEmbedder:
    """Image Embedder: ein Merkmalsvektor je Bild, zum Vergleichen (Kapitel 28)."""
    o = vision.ImageEmbedderOptions(
        base_options=_basis("merkmale"), running_mode=MODI[modus],
        l2_normalize=True, quantize=False)
    return vision.ImageEmbedder.create_from_options(o)
