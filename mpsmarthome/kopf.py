"""Kopfhaltung und Blendshapes aus dem Face Landmarker (Kapitel 12)."""
from __future__ import annotations

import math
from typing import Dict, Tuple

import numpy as np


def kopfwinkel(matrix) -> Tuple[float, float, float]:
    """Gieren, Nicken, Neigen in Grad aus der 4x4-Transformationsmatrix.

    Gieren (yaw): Kopf nach links/rechts drehen. Nicken (pitch): Kopf heben/senken.
    Neigen (roll): Kopf zur Schulter. Ein gespiegeltes Bild kehrt die Vorzeichen von
    Gieren und Neigen um; Nicken bleibt gleich.
    """
    r = np.asarray(matrix)[:3, :3]
    gieren = math.degrees(math.asin(max(-1.0, min(1.0, -r[2, 0]))))
    nicken = math.degrees(math.atan2(r[2, 1], r[2, 2]))
    neigen = math.degrees(math.atan2(r[1, 0], r[0, 0]))
    return gieren, nicken, neigen


def formen(blendshapes) -> Dict[str, float]:
    """Blendshapes eines Gesichts als Wörterbuch Name -> Wert (0…1)."""
    return {k.category_name: k.score for k in blendshapes}


def laecheln(f: Dict[str, float]) -> float:
    return (f["mouthSmileLeft"] + f["mouthSmileRight"]) / 2


def augen_zu(f: Dict[str, float]) -> float:
    return (f["eyeBlinkLeft"] + f["eyeBlinkRight"]) / 2
