"""Wer sitzt vor der Kamera? Gesichtsausschnitt -> Merkmalsvektor -> ähnlichste Person
(Kapitel 28). Kein Gesichtserkennungsmodell, sondern ein allgemeiner Image Embedder:
gut genug, um zwei bis vier Bewohner zu unterscheiden, nicht für Sicherheitszwecke.
"""
from __future__ import annotations

from pathlib import Path
from typing import Dict, Optional, Tuple

import numpy as np

from . import aufgaben
from .ausschnitt import ausschnitt


def gesicht_vektor(bgr, finder, einbetter) -> Optional[np.ndarray]:
    """Größtes Gesicht finden, ausschneiden und in einen Vektor verwandeln."""
    gesichter = finder.detect(aufgaben.mp_bild(bgr)).detections
    if not gesichter:
        return None
    box = max(gesichter, key=lambda d: d.bounding_box.width).bounding_box
    teil, _ = ausschnitt(bgr, box, rand=0.2, hoehe=224)
    r = einbetter.embed(aufgaben.mp_bild(teil))
    return np.array(r.embeddings[0].embedding, dtype=np.float32)


def speichern(pfad: str, personen: Dict[str, np.ndarray]) -> None:
    np.savez(pfad, **personen)


def laden(pfad: str) -> Dict[str, np.ndarray]:
    with np.load(pfad) as d:
        return {k: d[k] for k in d.files}


def wer(vektor: np.ndarray, personen: Dict[str, np.ndarray],
        grenze: float = 0.85) -> Tuple[str, float]:
    """(Name, Ähnlichkeit) der ähnlichsten Person; 'unbekannt' unter der Grenze."""
    besten = max(((name, float(np.dot(vektor, v))) for name, v in personen.items()),
                 key=lambda x: x[1])
    return besten if besten[1] >= grenze else ("unbekannt", besten[1])


def ordner_einlesen(ordner: str, finder, einbetter) -> Dict[str, np.ndarray]:
    """Je Unterordner (= Name) den Mittelwert der Vektoren aller Fotos."""
    import cv2
    personen = {}
    for person in sorted(p for p in Path(ordner).iterdir() if p.is_dir()):
        vektoren = [v for f in sorted(person.iterdir())
                    if (v := gesicht_vektor(cv2.imread(str(f)), finder, einbetter))
                    is not None]
        if vektoren:
            m = np.mean(vektoren, axis=0)
            personen[person.name] = m / np.linalg.norm(m)
    return personen
