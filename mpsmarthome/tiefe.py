"""Landmarken mit einer Tiefenkamera verbinden (Anhang A).

Voraussetzung: Farb- und Tiefenbild sind aufeinander ausgerichtet ("aligned"), d. h.
Pixel (u, v) zeigt in beiden Bildern denselben Punkt. Kinect-, RealSense- und
OAK-D-Treiber können das selbst.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Tuple

import numpy as np


@dataclass
class Kamera:
    """Innere Parameter (Intrinsics) in Pixeln, z. B. aus dem Treiber der Kamera."""
    fx: float
    fy: float
    cx: float
    cy: float


def tiefe_an(landmarke, tiefe_mm: np.ndarray, fenster: int = 5) -> Optional[float]:
    """Tiefe in Metern am Ort einer Landmarke: Median der gültigen Werte (> 0) in einem
    kleinen Fenster, denn Tiefenbilder haben Löcher an Kanten und Haaren."""
    h, w = tiefe_mm.shape
    u, v = int(landmarke.x * w), int(landmarke.y * h)
    if not (0 <= u < w and 0 <= v < h):
        return None
    r = fenster // 2
    feld = tiefe_mm[max(0, v - r):v + r + 1, max(0, u - r):u + r + 1]
    gueltig = feld[feld > 0]
    return float(np.median(gueltig)) / 1000 if gueltig.size else None


def punkt_3d(landmarke, tiefe_m: float, kamera: Kamera, breite: int,
             hoehe: int) -> Tuple[float, float, float]:
    """Pixel + Tiefe -> Punkt im Kamerakoordinatensystem (Meter, Lochkameramodell)."""
    u, v = landmarke.x * breite, landmarke.y * hoehe
    return ((u - kamera.cx) * tiefe_m / kamera.fx,
            (v - kamera.cy) * tiefe_m / kamera.fy,
            tiefe_m)
