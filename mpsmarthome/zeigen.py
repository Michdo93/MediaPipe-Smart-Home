"""Worauf zeigt jemand? Zwei Strahlen: der gestreckte Arm (Pose) oder der Zeigefinger
(Hand Landmarker) – Kapitel 25."""
from __future__ import annotations

from typing import Optional, Sequence, Tuple

from . import handformen
from .koerper import P, winkel
from .zonen import Zone


def zeigearm(bild, welt, min_winkel: float = 150.0) -> Optional[str]:
    """'L' oder 'R' für den gestreckten, vom Körper weg zeigenden Arm, sonst None."""
    beste, weite = None, 0.0
    for s in "LR":
        sch, ell, hand = (welt[P[f"{t} {s}"]]
                          for t in ("Schulter", "Ellbogen", "Handgelenk"))
        if winkel(sch, ell, hand) < min_winkel:
            continue                                 # Arm angewinkelt: zeigt nicht
        abstand = ((hand.x - sch.x) ** 2 + (hand.y - sch.y) ** 2) ** 0.5
        hueft_y = welt[P[f"Hüfte {s}"]].y
        if hand.y > hueft_y - 0.1:
            continue                                 # Arm hängt nach unten
        if abstand > weite:
            beste, weite = s, abstand
    return beste


def strahl(bild, arm: str) -> Tuple[Tuple[float, float], Tuple[float, float]]:
    """Start (Zeigefinger) und Richtung (Ellbogen -> Zeigefinger) in Bildanteilen."""
    e, f = bild[P[f"Ellbogen {arm}"]], bild[P[f"Zeigefinger {arm}"]]
    return (f.x, f.y), (f.x - e.x, f.y - e.y)


def zeigefinger(hand, breite: int, hoehe: int):
    """Strahl des Zeigefingers, wenn nur er (ggf. mit Daumen) gestreckt ist, sonst None.
    Start = Fingerspitze (8), Richtung = Grundgelenk (5) -> Spitze, in Bildanteilen."""
    finger = handformen.gestreckt(handformen.pixel(hand, breite, hoehe))
    if [f for f in finger if f != "daumen"] != ["zeige"]:
        return None
    g, s = hand[5], hand[8]
    return (s.x, s.y), (s.x - g.x, s.y - g.y)


def ziel(start, richtung, zonen: Sequence[Zone], breite: int, hoehe: int,
         schritte: int = 400) -> Optional[Zone]:
    """Erste Zone, die der Strahl trifft (in Pixeln abgetastet, bis zum Bildrand)."""
    dx, dy = richtung[0] * breite, richtung[1] * hoehe
    laenge = (dx * dx + dy * dy) ** 0.5 or 1.0
    dx, dy = dx / laenge, dy / laenge                # Einheitsvektor in Pixeln
    x, y = start[0] * breite, start[1] * hoehe
    schritt = max(breite, hoehe) / schritte
    while 0 <= x < breite and 0 <= y < hoehe:
        for z in zonen:
            if z.enthaelt(x, y, breite, hoehe):
                return z
        x, y = x + dx * schritt, y + dy * schritt
    return None
