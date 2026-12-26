"""Handformen aus den 21 Landmarken (Kapitel 7): gestreckte Finger, Pinzettengriff.

Winkel rechnen wir mit den Bildkoordinaten, umgerechnet in Pixel (pixel()); sie zeigen die
Beugung der Finger deutlicher als die Weltkoordinaten (Messung in Kapitel 7). Abstände in
Zentimetern rechnen wir mit den Weltkoordinaten.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Dict, List

# Gelenke je Finger: Grundgelenk, Mittelgelenk, Endgelenk, Spitze
FINGER = {
    "daumen":  (1, 2, 3, 4),
    "zeige":   (5, 6, 7, 8),
    "mittel":  (9, 10, 11, 12),
    "ring":    (13, 14, 15, 16),
    "klein":   (17, 18, 19, 20),
}


@dataclass
class Punkt:
    x: float
    y: float
    z: float


def pixel(landmarken, breite: int, hoehe: int) -> List[Punkt]:
    """Normierte Landmarken in Pixel; z hat ungefähr den Maßstab von x."""
    return [Punkt(p.x * breite, p.y * hoehe, p.z * breite) for p in landmarken]


def _v(a, b):
    return (b.x - a.x, b.y - a.y, b.z - a.z)


def winkel(a, b, c) -> float:
    """Winkel bei b zwischen den Strecken b->a und b->c in Grad (180 = gestreckt)."""
    u, v = _v(b, a), _v(b, c)
    nu = math.sqrt(sum(x * x for x in u))
    nv = math.sqrt(sum(x * x for x in v))
    if nu == 0 or nv == 0:
        return 0.0
    cos = sum(x * y for x, y in zip(u, v)) / (nu * nv)
    return math.degrees(math.acos(max(-1.0, min(1.0, cos))))


def abstand(a, b) -> float:
    return math.dist((a.x, a.y, a.z), (b.x, b.y, b.z))


def fingerwinkel(punkte) -> Dict[str, float]:
    """Kleinster Gelenkwinkel je Finger: nahe 180° gestreckt, deutlich kleiner gebeugt."""
    erg = {}
    for name, (g, m, e, s) in FINGER.items():
        erg[name] = min(winkel(punkte[g], punkte[m], punkte[e]),
                        winkel(punkte[m], punkte[e], punkte[s]))
    return erg


def gestreckt(punkte, grenze: float = 160.0, daumen_grenze: float = 150.0) -> List[str]:
    """Namen der gestreckten Finger (punkte aus pixel()).

    Der Daumen muss zusätzlich vom Grundgelenk des kleinen Fingers weg zeigen:
    eingeklappt liegt seine Spitze über der Handfläche.
    """
    w = fingerwinkel(punkte)
    erg = [n for n in ("zeige", "mittel", "ring", "klein") if w[n] >= grenze]
    breite = abstand(punkte[5], punkte[17])      # Handbreite an den Fingeransätzen
    daumen_weg = abstand(punkte[4], punkte[17]) > 1.2 * breite
    if w["daumen"] >= daumen_grenze and daumen_weg:
        erg.insert(0, "daumen")
    return erg


def pinzette(welt) -> float:
    """Abstand Daumen- zu Zeigefingerspitze in Zentimetern."""
    return abstand(welt[4], welt[8]) * 100
