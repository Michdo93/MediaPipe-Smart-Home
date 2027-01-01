"""Haltungen aus den Weltkoordinaten einer Pose (Kapitel 14).

Regeln statt Training: Rumpfneigung, Kniewinkel und die Lage der Handgelenke reichen
für die Haltungen, die das Smart Home braucht.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from .koerper import P, mitte, sichtbar, winkel


@dataclass
class Merkmale:
    rumpf: float        # Neigung Hüfte->Schulter gegen die Senkrechte, Grad (0 = aufrecht)
    knie: float         # Kniewinkel des gestreckteren Beins (180 = gestreckt)
    huefte: float       # Hüftwinkel Schulter-Hüfte-Knie, Mittel (180 = gestreckt)
    arme_oben: int      # Zahl der Handgelenke mehr als 10 cm über der Schulter
    arme_seitlich: int  # Zahl der Arme etwa waagerecht zur Seite
    beine: bool         # Knie und Knöchel im Bild sichtbar?


def merkmale(welt, bild) -> Merkmale:
    """`welt`: pose_world_landmarks[i], `bild`: pose_landmarks[i] derselben Person."""
    s = mitte(bild[P["Schulter L"]], bild[P["Schulter R"]])
    h = mitte(bild[P["Hüfte L"]], bild[P["Hüfte R"]])
    # Rumpfneigung aus den Bildkoordinaten: Weltkoordinaten richten sich am Körper aus
    rumpf = math.degrees(math.atan2(abs(s.x - h.x), abs(h.y - s.y) or 1e-6))
    knie = max(winkel(welt[P["Hüfte L"]], welt[P["Knie L"]], welt[P["Knöchel L"]]),
               winkel(welt[P["Hüfte R"]], welt[P["Knie R"]], welt[P["Knöchel R"]]))
    huefte = (winkel(welt[P["Schulter L"]], welt[P["Hüfte L"]], welt[P["Knie L"]]) +
              winkel(welt[P["Schulter R"]], welt[P["Hüfte R"]], welt[P["Knie R"]])) / 2
    oben = sum(welt[P[f"Handgelenk {s_}"]].y < welt[P[f"Schulter {s_}"]].y - 0.10
               for s_ in "LR")
    seitlich = 0
    for s_ in "LR":
        sch, ell, hand = (welt[P[f"{t} {s_}"]]
                          for t in ("Schulter", "Ellbogen", "Handgelenk"))
        arm = winkel(sch, ell, hand) > 140                       # Arm gestreckt
        hoehe = abs(hand.y - sch.y) < 0.15                       # etwa auf Schulterhöhe
        seitlich += arm and hoehe and abs(hand.x - sch.x) > 0.3
    beine = all(sichtbar(bild[P[f"{t} {s_}"]]) for t in ("Knie", "Knöchel") for s_ in "LR")
    return Merkmale(rumpf, knie, huefte, oben, seitlich, beine)


def haltung(m: Merkmale) -> str:
    """liegen, sitzen, hocken, stehen oder Oberkörper – dazu Arme oben/seitlich."""
    if m.rumpf > 60:
        return "liegen"                 # Arme: Weltkoordinaten folgen hier dem Körper
    if not m.beine:
        grund = "Oberkörper"            # Beine nicht im Bild: keine Aussage
    elif m.huefte < 130 and m.knie < 140:
        grund = "hocken" if m.knie < 80 else "sitzen"
    else:
        grund = "stehen"
    if m.arme_oben:
        return f"{grund}, {'beide Arme' if m.arme_oben == 2 else 'ein Arm'} gehoben"
    if m.arme_seitlich == 2:
        return f"{grund}, Arme seitlich"
    return grund
