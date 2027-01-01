"""Bewegte Gesten aus dem Verlauf eines Handpunkts: Wischen, Kreis, Drehwinkel (Kapitel 9).

Alle Koordinaten sind normiert (0…1, wie die Landmarken), Zeiten in Millisekunden.
"""
from __future__ import annotations

import math
from collections import deque
from typing import Optional


class Spur:
    """Die letzten Positionen eines Punkts (z. B. Handmitte) mit Zeitstempel."""

    def __init__(self, dauer_ms: int = 1500):
        self.dauer_ms = dauer_ms
        self.punkte: deque = deque()

    def hinzu(self, zeit_ms: int, x: float, y: float) -> None:
        self.punkte.append((zeit_ms, x, y))
        while self.punkte and zeit_ms - self.punkte[0][0] > self.dauer_ms:
            self.punkte.popleft()

    def leeren(self) -> None:
        self.punkte.clear()

    def seit(self, ms: int):
        """Punkte der letzten `ms` Millisekunden."""
        if not self.punkte:
            return []
        ende = self.punkte[-1][0]
        return [p for p in self.punkte if ende - p[0] <= ms]


def handmitte(landmarken) -> tuple[float, float]:
    """Mittelpunkt aus Handgelenk (0) und den Grundgelenken der Finger (5, 9, 13, 17)."""
    punkte = [landmarken[i] for i in (0, 5, 9, 13, 17)]
    return (sum(p.x for p in punkte) / 5, sum(p.y for p in punkte) / 5)


def wischen(spur: Spur, weg: float = 0.25, zeit_ms: int = 600,
            gerade: float = 2.0, bahn: float = 0.9) -> Optional[str]:
    """'rechts', 'links', 'hoch', 'runter' oder None.

    Wischen heißt: in höchstens `zeit_ms` mindestens `weg` Bildbreiten zurückgelegt,
    die Hauptrichtung ist mindestens `gerade`-mal länger als die Querrichtung, und die
    Bahn ist fast gerade (Luftlinie mindestens `bahn` mal Weglänge – ein Kreisbogen
    erreicht das nicht). Die Richtung bezieht sich auf das Kamerabild.
    """
    punkte = spur.seit(zeit_ms)
    if len(punkte) < 3:
        return None
    dx = punkte[-1][1] - punkte[0][1]
    dy = punkte[-1][2] - punkte[0][2]
    laenge = sum(math.hypot(b[1] - a[1], b[2] - a[2]) for a, b in zip(punkte, punkte[1:]))
    if laenge == 0 or math.hypot(dx, dy) < bahn * laenge:
        return None
    if abs(dx) >= weg and abs(dx) >= gerade * abs(dy):
        return "rechts" if dx > 0 else "links"
    if abs(dy) >= weg and abs(dy) >= gerade * abs(dx):
        return "runter" if dy > 0 else "hoch"
    return None


def kreis(spur: Spur, umlauf: float = 300.0, radius: float = 0.05) -> Optional[str]:
    """'rechtsrum' oder 'linksrum', wenn die Spur `umlauf` Grad um ihren Mittelpunkt
    überstreicht (im Bild gesehen); sonst None. Zu kleine Kreise zählen nicht, ebenso
    Bahnen, deren Abstand zur Mitte stark schwankt (Hin- und Herbewegungen)."""
    punkte = list(spur.punkte)
    if len(punkte) < 10:
        return None
    mx = sum(p[1] for p in punkte) / len(punkte)
    my = sum(p[2] for p in punkte) / len(punkte)
    abstaende = [math.hypot(p[1] - mx, p[2] - my) for p in punkte]
    mittel = sum(abstaende) / len(abstaende)
    if mittel < radius:
        return None
    streuung = (sum((a - mittel) ** 2 for a in abstaende) / len(abstaende)) ** 0.5
    if streuung > 0.35 * mittel:        # kein Kreis: Abstand zur Mitte schwankt stark
        return None
    summe = 0.0
    vorher = math.atan2(punkte[0][2] - my, punkte[0][1] - mx)
    for _, x, y in punkte[1:]:
        jetzt = math.atan2(y - my, x - mx)
        d = jetzt - vorher
        d = (d + math.pi) % (2 * math.pi) - math.pi      # in -180°…180°
        summe += d
        vorher = jetzt
    grad = math.degrees(summe)
    if grad >= umlauf:
        return "rechtsrum"          # y zeigt nach unten: positiv = im Uhrzeigersinn
    if grad <= -umlauf:
        return "linksrum"
    return None


def drehwinkel(landmarken, breite: int = 1, hoehe: int = 1) -> float:
    """Neigung der Hand in Grad: 0 = Finger zeigen nach oben, positiv = nach links
    gekippt (im Bild gegen den Uhrzeigersinn). Gemessen vom Handgelenk (0) zum
    Grundgelenk des Mittelfingers (9); Breite und Höhe gleichen das Seitenverhältnis aus."""
    a, b = landmarken[0], landmarken[9]
    return math.degrees(math.atan2((a.x - b.x) * breite, (a.y - b.y) * hoehe))
