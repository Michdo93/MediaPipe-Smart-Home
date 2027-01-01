"""Namen und Hilfsfunktionen für die 33 Landmarken des Pose Landmarker (ab Kapitel 13)."""
from __future__ import annotations

import math

NAMEN = [
    "Nase", "Auge innen L", "Auge L", "Auge außen L", "Auge innen R", "Auge R",
    "Auge außen R", "Ohr L", "Ohr R", "Mund L", "Mund R",
    "Schulter L", "Schulter R", "Ellbogen L", "Ellbogen R", "Handgelenk L",
    "Handgelenk R", "kleiner Finger L", "kleiner Finger R", "Zeigefinger L",
    "Zeigefinger R", "Daumen L", "Daumen R", "Hüfte L", "Hüfte R", "Knie L", "Knie R",
    "Knöchel L", "Knöchel R", "Ferse L", "Ferse R", "Fußspitze L", "Fußspitze R",
]                       # L/R aus Sicht der Person
P = {n: i for i, n in enumerate(NAMEN)}


def winkel(a, b, c) -> float:
    """Winkel am Punkt b zwischen den Strecken b->a und b->c in Grad (3D-Weltpunkte)."""
    v = (a.x - b.x, a.y - b.y, a.z - b.z)
    w = (c.x - b.x, c.y - b.y, c.z - b.z)
    lv, lw = math.sqrt(sum(x * x for x in v)), math.sqrt(sum(x * x for x in w))
    if lv == 0 or lw == 0:
        return 0.0
    cos = sum(x * y for x, y in zip(v, w)) / (lv * lw)
    return math.degrees(math.acos(max(-1.0, min(1.0, cos))))


def mitte(a, b):
    """Mittelpunkt zweier Landmarken als einfaches Objekt mit x, y, z."""
    class _P:
        pass
    m = _P()
    m.x, m.y, m.z = (a.x + b.x) / 2, (a.y + b.y) / 2, (a.z + b.z) / 2
    return m


def sichtbar(p, grenze: float = 0.5) -> bool:
    return getattr(p, "visibility", 1.0) >= grenze
