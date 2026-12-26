"""Zonen im Kamerabild: Polygone in Bildanteilen, Treffer per Fußpunkt (Kapitel 17)."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

import cv2
import numpy as np
import yaml


@dataclass
class Zone:
    name: str
    ecken: List[Tuple[float, float]]    # Anteile von Breite und Höhe, 0…1
    item: str = ""

    def polygon(self, breite: int, hoehe: int) -> np.ndarray:
        return np.array([(x * breite, y * hoehe) for x, y in self.ecken], np.float32)

    def enthaelt(self, x: float, y: float, breite: int, hoehe: int) -> bool:
        """Liegt der Pixelpunkt (x, y) in der Zone (auch genau auf dem Rand)?"""
        punkt = (float(x), float(y))
        return cv2.pointPolygonTest(self.polygon(breite, hoehe), punkt, False) >= 0


def laden(pfad: str) -> List[Zone]:
    daten = yaml.safe_load(Path(pfad).read_text(encoding="utf-8"))
    return [Zone(name, [tuple(e) for e in z["ecken"]], z.get("item", ""))
            for name, z in daten["zonen"].items()]


def fusspunkt(box) -> Tuple[float, float]:
    """Mitte der Unterkante eines Rahmens: dort steht die Person auf dem Boden."""
    return box.origin_x + box.width / 2, box.origin_y + box.height


def belegung(zonen: Sequence[Zone], rahmen, breite: int, hoehe: int) -> Dict[str, int]:
    """Personen je Zone; eine Person zählt nur in der ersten passenden Zone."""
    zaehler = {z.name: 0 for z in zonen}
    for d in rahmen:
        x, y = fusspunkt(d.bounding_box)
        for z in zonen:
            if z.enthaelt(x, y, breite, hoehe):
                zaehler[z.name] += 1
                break
    return zaehler


def zeichnen(bgr, zonen: Sequence[Zone], belegt: Dict[str, int] | None = None):
    h, w = bgr.shape[:2]
    for z in zonen:
        poly = z.polygon(w, h).astype(np.int32)
        cv2.polylines(bgr, [poly], True, (255, 160, 0), 2, cv2.LINE_AA)
        x, y = poly.mean(axis=0)                       # Beschriftung in der Mitte
        text = z.name + (f": {belegt[z.name]}" if belegt else "")
        (tw, th), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
        cv2.putText(bgr, text, (int(x - tw / 2), int(y + th / 2)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 160, 0), 2, cv2.LINE_AA)
